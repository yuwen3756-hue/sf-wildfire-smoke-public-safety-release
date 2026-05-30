# Open Questions

## Minor Parsing Warnings

The script produced 2 warnings about `'NoneType' object has no attribute 'strip'` during NLP classification. These are minor edge cases in JSON response parsing where the model returned malformed output.

**Recommended action**: Consider adding more robust JSON extraction in the NLP client code to handle edge cases gracefully without warnings.

## Future Analysis

- Should run validation tests on the output data
- May want to compare NLP-added cases with manual review sample
- Consider cross-validation with keyword-based DV classification rates
