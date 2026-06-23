# Experimental Condition Design

Generated: 2026-06-07 16:13:35

| condition | name | scope | model_or_protocol | human_intervention | purpose | important_note |
| --- | --- | --- | --- | --- | --- | --- |
| A0 | General autonomous baseline | 10-instance clean diagnostic subset | qwen3_8b_general_autonomous_mini_swe_agent | No manual repair | Measure baseline autonomous agent behavior | Not full 50; later general-run artifacts were partial/audit-style. |
| A1 | Human-prompt single-shot | 50 target instances | qwen3_8b_human_prompt_v3 | No manual repair after prompt | Measure whether structured human prompt alone is sufficient | Full 50-instance ablation. |
| A2 | Failure-guided repair pipeline | 50 target instances | Failure-guided human-in-the-loop repair + SWE-bench validation | Yes, explicitly reported | Measure effect of failure analysis, validation, and targeted repair loop | Full 50-instance guided repair condition. |