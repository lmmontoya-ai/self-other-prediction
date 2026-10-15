# Invalid forecast handling

Recorded on 31 August 2026 after Contracting collection completed and before
its forecast scores were calculated. Engineering collection was still running.

The first analysis attempt exposed a validator error. The collector correctly
kept provider-verified responses that exhausted three attempts without a legal
forecast, but the analysis program refused any such draw. This would make the
registered panel impossible to analyze and would encourage selective
replacement after seeing which prompts were refused.

The corrected rule keeps all eight registered draws. A response from the exact
pinned model and provider that still has no legal forecast after three attempts
is scored as an invalid forecast. It remains in the denominator and is added to
the Jensen-Shannon support as a separate outcome. It is therefore an error, not
a missing value. A served-model or served-provider mismatch still stops the
analysis.

The report will show invalid forecast rates by setting and forecaster. No
Contracting or Engineering forecast score had been produced when this rule was
recorded. Office had no invalid forecasts, so its values do not change.
