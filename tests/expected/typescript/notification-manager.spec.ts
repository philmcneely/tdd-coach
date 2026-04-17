// notification-manager.spec.ts — RED phase
// Generated from: tests/inputs/typescript/notification-manager-spec.md
// Contracts confirmed via clarification:
//   - send(userId, {message, subject, priority}) → Promise<{sent, channel}>
//   - UserRepository.getById, EmailService.send, SmsService.send injected
//   - preferredChannel: 'email'|'sms', default email if unset
//   - Missing email address when email preferred → ContactUnavailableException
//   - Unknown userId → UserNotFoundException
//   - 10 normal/hour per user; urgent bypasses; urgent does NOT count toward limit
//   - getSentCount(userId): number — in-memory, per user, counts successes only
//
// Interface rule: UserRepository, EmailService, and SmsService are injected as
// interfaces. This is the correct pattern — the SUT depends on abstractions, so
// jest.fn() stubs can replace real implementations without jest.mock(). Each
// mock field below is declared as jest.Mocked<Interface> to enforce the contract.

import { NotificationManager } from './notification-manager';
import type { UserRepository } from './user-repository';
import type { EmailService } from './email-service';
import type { SmsService } from './sms-service';
import { UserNotFoundException } from './exceptions/user-not-found.exception';
import { RateLimitExceededException } from './exceptions/rate-limit-exceeded.exception';
import { ContactUnavailableException } from './exceptions/contact-unavailable.exception';

function makeUser(overrides: Record<string, unknown> = {}) {
  return { id: 'user-1', email: 'alice@example.com', phone: '+15550001234', preferredChannel: 'email', ...overrides };
}

async function sendN(mgr: NotificationManager, userId: string, n: number) {
  for (let i = 0; i < n; i++) {
    await mgr.send(userId, { message: `msg-${i}`, subject: 'Sub', priority: 'normal' });
  }
}

describe('NotificationManager', () => {
  let mgr: NotificationManager;
  let userRepo: jest.Mocked<UserRepository>;
  let emailSvc: jest.Mocked<EmailService>;
  let smsSvc: jest.Mocked<SmsService>;

  beforeEach(() => {
    userRepo  = { getById: jest.fn() } as jest.Mocked<UserRepository>;   // stub — provides user data; no real DB
    emailSvc  = { send: jest.fn() }    as jest.Mocked<EmailService>;      // mock — tracks calls; no real SMTP
    smsSvc    = { send: jest.fn() }    as jest.Mocked<SmsService>;        // mock — tracks calls; no real SMS gateway
    mgr = new NotificationManager(userRepo, emailSvc, smsSvc);
  });

  afterEach(() => jest.restoreAllMocks());

  describe('send()', () => {

    describe('user resolution', () => {
      it('[negative] throws UserNotFoundException when user does not exist', async () => {
        userRepo.getById.mockResolvedValue(null); // stub — simulates missing user
        await expect(mgr.send('unknown', { message: 'Hi', subject: 'Hi', priority: 'normal' }))
          .rejects.toThrow(UserNotFoundException);
      });

      it('[happy-path] calls UserRepository.getById with the correct userId', async () => {
        userRepo.getById.mockResolvedValue(makeUser()); // stub — returns a valid user
        emailSvc.send.mockResolvedValue(undefined);     // stub — email succeeds silently
        await mgr.send('user-1', { message: 'Hi', subject: 'Hi', priority: 'normal' });
        expect(userRepo.getById).toHaveBeenCalledWith('user-1'); // mock assertion — verifies delegation
      });
    });

    describe('channel routing', () => {
      it('[happy-path] routes to EmailService when user prefers email', async () => {
        userRepo.getById.mockResolvedValue(makeUser({ preferredChannel: 'email' })); // stub — email-preferred user
        emailSvc.send.mockResolvedValue(undefined);                                   // stub — email succeeds silently
        const result = await mgr.send('user-1', { message: 'Hi', subject: 'Hi', priority: 'normal' });
        expect(emailSvc.send).toHaveBeenCalledTimes(1); // mock assertion — email channel used
        expect(smsSvc.send).not.toHaveBeenCalled();     // mock assertion — SMS channel not used
        expect(result).toEqual({ sent: true, channel: 'email' });
      });

      it('[happy-path] routes to SmsService when user prefers sms', async () => {
        userRepo.getById.mockResolvedValue(makeUser({ preferredChannel: 'sms' })); // stub — sms-preferred user
        smsSvc.send.mockResolvedValue(undefined);                                   // stub — sms succeeds silently
        const result = await mgr.send('user-1', { message: 'Hi', subject: 'Hi', priority: 'normal' });
        expect(smsSvc.send).toHaveBeenCalledTimes(1); // mock assertion — SMS channel used
        expect(emailSvc.send).not.toHaveBeenCalled(); // mock assertion — email channel not used
        expect(result).toEqual({ sent: true, channel: 'sms' });
      });

      it('[edge] defaults to email when no preferredChannel is set', async () => {
        userRepo.getById.mockResolvedValue(makeUser({ preferredChannel: undefined })); // stub — no channel preference
        emailSvc.send.mockResolvedValue(undefined);                                     // stub — email succeeds silently
        const result = await mgr.send('user-1', { message: 'Hi', subject: 'Hi', priority: 'normal' });
        expect(result.channel).toBe('email');
      });

      it('[negative] throws ContactUnavailableException when user prefers email but has no email address', async () => {
        userRepo.getById.mockResolvedValue(makeUser({ preferredChannel: 'email', email: undefined })); // stub — missing email
        await expect(mgr.send('user-1', { message: 'Hi', subject: 'Hi', priority: 'normal' }))
          .rejects.toThrow(ContactUnavailableException);
      });
    });

    describe('rate limiting', () => {
      beforeEach(() => {
        userRepo.getById.mockResolvedValue(makeUser()); // stub — valid user for all rate-limit tests
        emailSvc.send.mockResolvedValue(undefined);     // stub — email always succeeds
      });

      it('[boundary] allows exactly 10 normal notifications', async () => {
        await expect(sendN(mgr, 'user-1', 10)).resolves.not.toThrow();
      });

      it('[negative] throws RateLimitExceededException on the 11th normal notification', async () => {
        await sendN(mgr, 'user-1', 10);
        await expect(mgr.send('user-1', { message: 'x', subject: 'x', priority: 'normal' }))
          .rejects.toThrow(RateLimitExceededException);
      });

      it('[edge] applies the rate limit per user independently', async () => {
        userRepo.getById.mockImplementation(async (id: string) => makeUser({ id, email: `${id}@x.com` })); // stub — per-user variant
        await sendN(mgr, 'user-1', 10);
        await expect(mgr.send('user-2', { message: 'x', subject: 'x', priority: 'normal' }))
          .resolves.not.toThrow();
      });

      it('[happy-path] does not throw when an urgent notification is sent after the normal limit is reached', async () => {
        await sendN(mgr, 'user-1', 10);
        await expect(mgr.send('user-1', { message: 'URGENT', subject: 'Alert', priority: 'urgent' }))
          .resolves.not.toThrow();
      });

      it('[edge] does not count urgent notifications toward the normal rate limit', async () => {
        await sendN(mgr, 'user-1', 9);
        for (let i = 0; i < 5; i++) {
          await mgr.send('user-1', { message: `u${i}`, subject: 'Alert', priority: 'urgent' });
        }
        await expect(mgr.send('user-1', { message: 'tenth', subject: 'Sub', priority: 'normal' }))
          .resolves.not.toThrow();
      });
    });
  });

  describe('getSentCount()', () => {
    beforeEach(() => {
      userRepo.getById.mockResolvedValue(makeUser()); // stub — valid user for all count tests
      emailSvc.send.mockResolvedValue(undefined);     // stub — email always succeeds
    });

    it('[edge] returns 0 before any notification is sent', () => {
      expect(mgr.getSentCount('user-1')).toBe(0);
    });

    it('[happy-path] increments by 1 after each successful send', async () => {
      await mgr.send('user-1', { message: 'Hi', subject: 'Hi', priority: 'normal' });
      expect(mgr.getSentCount('user-1')).toBe(1);
    });

    it('[edge] tracks counts independently per user', async () => {
      userRepo.getById.mockImplementation(async (id: string) => makeUser({ id, email: `${id}@x.com` })); // stub — per-user variant
      await sendN(mgr, 'user-1', 3);
      await sendN(mgr, 'user-2', 5);
      expect(mgr.getSentCount('user-1')).toBe(3);
      expect(mgr.getSentCount('user-2')).toBe(5);
    });

    it('[happy-path] counts urgent notifications in the total', async () => {
      await sendN(mgr, 'user-1', 10);
      await mgr.send('user-1', { message: 'URGENT', subject: 'Alert', priority: 'urgent' });
      expect(mgr.getSentCount('user-1')).toBe(11);
    });

    it('[negative] does not increment count when RateLimitExceededException is thrown', async () => {
      await sendN(mgr, 'user-1', 10);
      await mgr.send('user-1', { message: 'x', subject: 'x', priority: 'normal' }).catch(() => {});
      expect(mgr.getSentCount('user-1')).toBe(10);
    });
  });
});
