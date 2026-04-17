package com.example.tdd.categories;

/**
 * JUnit 4 category marker for happy-path tests.
 * Usage: @Category(HappyPath.class) on test methods or classes.
 * Run only happy-path tests: mvn test -Dgroups=com.example.tdd.categories.HappyPath
 */
public interface HappyPath {}
