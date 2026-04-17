package com.example.tdd.categories;

/**
 * JUnit 4 category marker for boundary-value tests.
 * Usage: @Category(Boundary.class) on test methods or classes.
 * Run only boundary tests: mvn test -Dgroups=com.example.tdd.categories.Boundary
 */
public interface Boundary {}
