package com.example.tdd.categories;

/**
 * JUnit 4 category marker for negative/error-path tests.
 * Usage: @Category(Negative.class) on test methods or classes.
 * Run only negative tests: mvn test -Dgroups=com.example.tdd.categories.Negative
 */
public interface Negative {}
