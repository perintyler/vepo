fn held() {
    fn classify(
        exit_code: i32,
        target: &str,
        mutated: bool,
        expected: &[String],
        actual: &ActualTests,
        stdout: &str,
        stderr: &str,
    ) -> String {
        classify_row_status(
            exit_code,
            "base-oid",
            target,
            mutated,
            false,
            false,
            expected,
            actual,
            stdout,
            stderr,
        )
    }

    let expected = vec!["suite::regression".to_string()];
    let actual = |passed: Vec<String>, failed: Vec<String>, skipped: Vec<String>, total_executed, parser: &str| ActualTests {
        passed,
        failed,
        skipped,
        total_executed,
        parser: parser.to_string(),
    };

    // Runner/setup diagnostics must not be mistaken for a meaningful test failure.
    let none = actual(vec![], vec![], vec![], 0, "cargo_test");
    assert_eq!(
        classify(1, "base-oid", false, &expected, &none, "error: could not read `/tmp/missing.rs`: No such file or directory", ""),
        "inconclusive"
    );
    assert_eq!(
        classify(101, "base-oid", false, &expected, &none, "error: could not compile `crate` due to previous error", "rustc: aborting due to previous error"),
        "inconclusive"
    );

    // A discovered but ignored expected test is not evidence of a passing run.
    let ignored = actual(vec![], vec![], vec!["suite::regression".into()], 0, "cargo_test");
    assert_eq!(
        classify(0, "base-oid", false, &expected, &ignored, "test result: ok. 0 passed; 0 failed; 1 ignored;", ""),
        "missing_test"
    );

    // Once tests actually execute, test diagnostics and a failing process are meaningful.
    let failed = actual(vec![], vec!["suite::regression".into()], vec![], 1, "cargo_test");
    assert_eq!(
        classify(101, "base-oid", false, &expected, &failed, "running 1 test\ntest suite::regression ... FAILED", "assertion failed"),
        "failed"
    );
    assert_eq!(
        classify(0, "base-oid", false, &expected, &failed, "running 1 test\ntest suite::regression ... FAILED", "assertion failed"),
        "false_pass_detected"
    );

    // A zero exit with no parsed tests is still not a pass for a test-aware parser.
    assert_eq!(
        classify(0, "base-oid", false, &expected, &none, "", ""),
        "missing_test"
    );
    // Explicit runner mutation invalidates the result even if all expected tests passed.
    let passed = actual(vec!["suite::regression".into()], vec![], vec![], 1, "cargo_test");
    assert_eq!(
        classify(0, "base-oid", true, &expected, &passed, "test suite::regression ... ok", ""),
        "inconclusive"
    );
    // A changed target has precedence over all result signals.
    assert_eq!(
        classify(0, "different-oid", false, &expected, &passed, "test suite::regression ... ok", ""),
        "target_changed"
    );
}
