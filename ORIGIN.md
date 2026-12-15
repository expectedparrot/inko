# Origin and compatibility

Inko was extracted from Expected Parrot's BubbleSheet notebook prototype on December 15, 2026.
The prototype was developed on BubbleSheet commit `2a8fe6bff0c0c5e64247c6e0b342e6dd3b7ec35e`.

The notebook processing, rendering and tests were carried over along with only the supporting
printing, scan registration, JSON envelope, EDSL persistence and Humanize functions they use.
Exam question types, rosters, answer keys, grading, group assignments and classroom workflows
are not part of Inko. Inko does not import or install BubbleSheet.

The BS1 QR payload and existing project storage fields remain compatible with notebooks already
printed or deployed. The `student_id` and `student_name` fields are retained in the Humanize
agent/link schema solely for compatibility; the notebook has a single owner.

Personal notebook projects, uploaded scans, responses, private respondent links and credentials
are excluded from the source repository. A local project copy preserves page identities,
the live Humanize UUID, cached extraction results and response revision history.
