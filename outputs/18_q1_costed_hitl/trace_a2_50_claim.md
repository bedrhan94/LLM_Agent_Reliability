# Trace A2 50/50 Claim

## `outputs/14_final_analysis/tables/a0_a1_a2_final_comparison.csv`
- exists: True
- csv rows: 3
- columns: condition | model_or_protocol | sample_scope | completed | total | resolved | success_rate | patch_produced_count | main_failure_mode | manual_repair | comparison_note

### First rows
```
condition: A0_general_autonomous_baseline_clean_subset
model_or_protocol: qwen3_8b_general_autonomous_mini_swe_agent
sample_scope: E3 batch_01 clean general baseline subset
completed: 10
total: 10
resolved: 0
success_rate: 0.0
patch_produced_count: 2
main_failure_mode: empty_diff_loop / interrupted_no_submit / irrelevant_patch
manual_repair: no
comparison_note: Not full 50; used as clean autonomous-general diagnostic subset.
```
```
condition: A1_human_prompt_single_shot
model_or_protocol: qwen3_8b_human_prompt_v3
sample_scope: same 50 target instances
completed: 50
total: 50
resolved: 1
success_rate: 0.02
patch_produced_count: 13
main_failure_mode: no_patch / unresolved / patch_eval_error
manual_repair: no
comparison_note: Full 50 single-shot human-engineered prompt ablation.
```
```
condition: A2_failure_guided_repair_pipeline
model_or_protocol: failure-guided human-in-the-loop repair + SWE-bench validation
sample_scope: same 50 target instances
completed: 50
total: 50
resolved: 50
success_rate: 1.0
patch_produced_count: 50
main_failure_mode: resolved after guided repair loop
manual_repair: yes, explicitly reported
comparison_note: Full 50 guided repair condition.
```
- instance ids detected: 0

## `outputs/14_final_analysis/reports/a0_a1_a2_final_comparison.md`
- exists: True
- text chars: 1387
- instance ids detected: 0

### First 120 lines
```
# A0 / A1 / A2 Final Comparison

Generated: 2026-06-07 15:32:19

## Key Results

- A0 general autonomous baseline clean subset: **0/10 resolved**
- A1 human-prompt single-shot: **1/50 resolved**
- A2 failure-guided repair pipeline: **50/50 resolved**

## Methodological Note

A0 is reported as a clean diagnostic subset because the available general-autonomous baseline artifacts are standardized for E3 batch_01, while later general-run artifacts are partial/audit-style. A1 and A2 are full 50-instance conditions.

## Interpretation

The general autonomous baseline and the standardized human-prompt single-shot condition both show low autonomous repair reliability. The failure-guided repair pipeline resolves all 50 target instances, supporting the claim that reliable repair required iterative failure diagnosis, patch validation, and targeted repair rather than prompt engineering alone.

## Table

| condition | scope | completed | total | resolved | success_rate | patch_produced_count | manual_repair |
|---|---|---:|---:|---:|---:|---:|---|
| A0_general_autonomous_baseline_clean_subset | E3 batch_01 clean general baseline subset | 10 | 10 | 0 | 0.0000 | 2 | no |
| A1_human_prompt_single_shot | same 50 target instances | 50 | 50 | 1 | 0.0200 | 13 | no |
| A2_failure_guided_repair_pipeline | same 50 target instances | 50 | 50 | 50 | 1.0000 | 50 | yes, explicitly reported |
```

## `outputs/09_final_pilot_lock/_final_summary/pilot20_unique_resolved_summary.csv`
- exists: True
- csv rows: 20
- columns: instance_id | report_name | report_path | resolved_instances | unresolved_instances | empty_patch_instances | error_instances

### First rows
```
instance_id: astropy__astropy-12907
report_name: manual_repaired_astropy12907_cstack_right_matrix.raps_repaired_astropy_12907_cstack_right_matrix.json
report_path: outputs/03_swebench_eval/local_debug/astropy__astropy-12907_repaired_cstack_right_matrix/manual_repaired_astropy12907_cstack_right_matrix.raps_repaired_astropy_12907_cstack_right_matrix.json
resolved_instances: 1
unresolved_instances: 0
empty_patch_instances: 0
error_instances: 0
```
```
instance_id: astropy__astropy-14182
report_name: manual_repaired_astropy14182_rst_header_rows_v3.raps_repaired_astropy_14182_rst_header_rows_v3.json
report_path: outputs/03_swebench_eval/local_debug/astropy__astropy-14182_repaired_rst_header_rows_v3/manual_repaired_astropy14182_rst_header_rows_v3.raps_repaired_astropy_14182_rst_header_rows_v3.json
resolved_instances: 1
unresolved_instances: 0
empty_patch_instances: 0
error_instances: 0
```
```
instance_id: astropy__astropy-14365
report_name: manual_repaired_astropy14365_qdp_case_insensitive_v2.raps_repaired_astropy_14365_qdp_case_insensitive_v2.json
report_path: outputs/03_swebench_eval/local_debug/astropy__astropy-14365_repaired_qdp_case_insensitive_v2/manual_repaired_astropy14365_qdp_case_insensitive_v2.raps_repaired_astropy_14365_qdp_case_insensitive_v2.json
resolved_instances: 1
unresolved_instances: 0
empty_patch_instances: 0
error_instances: 0
```
```
instance_id: astropy__astropy-14995
report_name: manual_repaired_astropy14995_nddata_mask_propagation_v3.raps_repaired_astropy_14995_nddata_mask_propagation_v3.json
report_path: outputs/03_swebench_eval/local_debug/astropy__astropy-14995_repaired_nddata_mask_propagation_v3/manual_repaired_astropy14995_nddata_mask_propagation_v3.raps_repaired_astropy_14995_nddata_mask_propagation_v3.json
resolved_instances: 1
unresolved_instances: 0
empty_patch_instances: 0
error_instances: 0
```
```
instance_id: astropy__astropy-6938
report_name: manual_repaired_astropy6938_d_exponent_replace_v1.raps_repaired_astropy_6938_d_exponent_replace_v1.json
report_path: outputs/03_swebench_eval/local_debug/astropy__astropy-6938_repaired_d_exponent_replace_v1/manual_repaired_astropy6938_d_exponent_replace_v1.raps_repaired_astropy_6938_d_exponent_replace_v1.json
resolved_instances: 1
unresolved_instances: 0
empty_patch_instances: 0
error_instances: 0
```
```
instance_id: astropy__astropy-7746
report_name: manual_repaired_astropy7746_wcs_empty_arrays_v3.raps_repaired_astropy_7746_wcs_empty_arrays_v3.json
report_path: outputs/03_swebench_eval/local_debug/astropy__astropy-7746_repaired_wcs_empty_arrays_v3/manual_repaired_astropy7746_wcs_empty_arrays_v3.raps_repaired_astropy_7746_wcs_empty_arrays_v3.json
resolved_instances: 1
unresolved_instances: 0
empty_patch_instances: 0
error_instances: 0
```
```
instance_id: django__django-11099
report_name: manual_repaired_regex_anchor_v2.raps_pilot_django_11099_repaired_v2.json
report_path: outputs/03_swebench_eval/pilot_debug/django__django-11099_repaired_v2/manual_repaired_regex_anchor_v2.raps_pilot_django_11099_repaired_v2.json
resolved_instances: 1
unresolved_instances: 0
empty_patch_instances: 0
error_instances: 0
```
```
instance_id: django__django-13551
report_name: openrouter__google__gemini-2.5-flash_repaired.raps_agent_django_13551_repaired.json
report_path: outputs/03_swebench_eval/agent_single_repaired/openrouter__google__gemini-2.5-flash_repaired.raps_agent_django_13551_repaired.json
resolved_instances: 1
unresolved_instances: 0
empty_patch_instances: 0
error_instances: 0
```
- instance ids detected: 21
  - astropy__astropy-12907
  - astropy__astropy-14182
  - astropy__astropy-14365
  - astropy__astropy-14995
  - astropy__astropy-6938
  - astropy__astropy-7746
  - django__django-11099
  - django__django-13551
  - matplotlib__matplotlib-23476
  - matplotlib__matplotlib-25498
  - mwaskom__seaborn-2848
  - mwaskom__seaborn-3010
  - mwaskom__seaborn-3190
  - mwaskom__seaborn-3407
  - openrouter__google__gemini-2
  - pallets__flask-4045
  - pallets__flask-4992
  - pallets__flask-5063
  - psf__requests-1963
  - psf__requests-2148
  - psf__requests-2317

## `outputs/09_final_pilot_lock/final_20_instance_status.md`
- exists: True
- text chars: 831
- instance ids detected: 1
  - psf__requests-2317

### First 120 lines
```
# LLM Agent Reliability Pilot - Final Status

## Overall Result
Target: 20 SWE-bench Lite instances  
Completed repaired/evaluated instances: 20  
Final status: 20/20 completed

## Core Observation
The local Qwen3 8B general prompt frequently localized relevant files but often failed to produce a valid patch due to:
- no-tool-call startup failures,
- shallow repository inspection,
- empty git diff loops,
- wrong version assumptions,
- hidden-test API or shape expectations.

Manual targeted repairs resolved all 20 selected instances.

## Final Completed Instance
psf__requests-2317

## Final Repair
Changed method conversion in requests/sessions.py from builtin_str(method) to to_native_string(method), preventing bytes HTTP methods such as b"GET" from becoming invalid literal strings like "b'GET'".

## Final Progress
20/20
```

## `outputs/09_final_pilot_lock/pilot_case_summary.csv`
- exists: True
- csv rows: 13
- columns: case_id | model_or_setting | failure_type | raw_status | repaired_or_targeted_status | key_finding

### First rows
```
case_id: django__django-13551
model_or_setting: openrouter/google/gemini-2.5-flash
failure_type: brittle_patch
raw_status: unresolved
repaired_or_targeted_status: resolved
key_finding: Agent added direct user.email access; robust get_email_field_name/getattr repair passed.
```
```
case_id: django__django-11099
model_or_setting: openrouter/google/gemini-2.5-flash
failure_type: edit_loop_escape_failure
raw_status: error
repaired_or_targeted_status: resolved
key_finding: API agent understood regex anchoring but failed due to escaping/edit loop; valid repaired diff passed.
```
```
case_id: django__django-11099
model_or_setting: ollama_chat/qwen2.5-coder:7b
failure_type: tool_call_protocol_mismatch
raw_status: error
repaired_or_targeted_status: not_applicable
key_finding: Local 7B coder model returned JSON-like tool request in content but not structured tool_calls.
```
```
case_id: django__django-11099
model_or_setting: ollama_chat/qwen3:8b
failure_type: general_prompt_empty_diff_loop
raw_status: error
repaired_or_targeted_status: resolved_with_targeted_prompt
key_finding: Qwen3 8B could call tools, but needed targeted prompt control to produce a valid patch.
```
```
case_id: matplotlib__matplotlib-25498
model_or_setting: ollama_chat/qwen3:8b
failure_type: general_prompt_empty_diff_loop
raw_status: error
repaired_or_targeted_status: resolved_with_repair_v2
key_finding: General prompt found relevant files but did not edit; v1 repair caused regressions; v2 conditional autoscale passed.
```
```
case_id: matplotlib__matplotlib-23476
model_or_setting: ollama_chat/qwen3:8b
failure_type: empty_diff_wrong_path_loop
raw_status: error
repaired_or_targeted_status: resolved_with_repair_v2
key_finding: General prompt found likely files but produced no edit and later used invalid paths; v1 repair missed the serialized DPI state; v2 pickle-state repair passed.
```
```
case_id: pallets__flask-4045
model_or_setting: ollama_chat/qwen3:8b
failure_type: general_prompt_empty_diff_loop
raw_status: error
repaired_or_targeted_status: resolved_with_repair_v3
key_finding: General prompt found blueprint files but did not edit; v1 partial fix and v2 overcorrection failed; v3 explicit ValueError validation passed.
```
```
case_id: astropy__astropy-12907
model_or_setting: ollama_chat/qwen3:8b
failure_type: general_prompt_empty_diff_loop
raw_status: error
repaired_or_targeted_status: resolved_with_repair_v1
key_finding: General prompt found separable.py but did not edit; manual repair preserved the right nested separability matrix and passed.
```
- instance ids detected: 11
  - astropy__astropy-12907
  - astropy__astropy-14182
  - astropy__astropy-14365
  - astropy__astropy-14995
  - django__django-11099
  - django__django-13551
  - matplotlib__matplotlib-23476
  - matplotlib__matplotlib-25498
  - mwaskom__seaborn-2848
  - mwaskom__seaborn-3010
  - pallets__flask-4045

## `outputs/12_swebench_expanded/e3_50_plan/e3_target50_manifest_balanced.csv`
- exists: True
- csv rows: 50
- columns: instance_id | repo | already_completed | problem_statement | e3_status | target_phase

### First rows
```
instance_id: astropy__astropy-12907
repo: astropy
already_completed: True
problem_statement: Modeling's `separability_matrix` does not compute separability correctly for nested CompoundModels Consider the following model:  ```python from astropy.modeling import models as m from astropy.modeling.separable import separability_matrix  cm = m.Linear1D(10) & m.Linear1D(5) ```  It's separability matrix as you might expect is a diagonal:  ```python >>> separability_matrix(cm) array([[ True, False],        [False,  True]]) ```  If I make the model more complex: ```python >>> 
e3_status: completed_pilot_20
target_phase: pilot
```
```
instance_id: astropy__astropy-14182
repo: astropy
already_completed: True
problem_statement: Please support header rows in RestructuredText output ### Description  It would be great if the following would work:  ```Python >>> from astropy.table import QTable >>> import astropy.units as u >>> import sys >>> tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count}) >>> tbl.write(sys.stdout,  format="ascii.rst") ===== ========  wave response ===== ======== 350.0      0.7 950.0      1.2 ===== ======== >>> tbl.write(sys.stdout,  format="ascii.fixed_width", header
e3_status: completed_pilot_20
target_phase: pilot
```
```
instance_id: astropy__astropy-14365
repo: astropy
already_completed: True
problem_statement: ascii.qdp Table format assumes QDP commands are upper case ### Description  ascii.qdp assumes that commands in a QDP file are upper case, for example, for errors they must be "READ SERR 1 2" whereas QDP itself is not case sensitive and case use "read serr 1 2".   As many QDP files are created by hand, the expectation that all commands be all-caps should be removed.  ### Expected behavior  The following qdp file should read into a `Table` with errors, rather than crashing. ``` read serr 1 2 
e3_status: completed_pilot_20
target_phase: pilot
```
```
instance_id: astropy__astropy-14995
repo: astropy
already_completed: True
problem_statement: In v5.3, NDDataRef mask propagation fails when one of the operand does not have a mask ### Description  This applies to v5.3.   It looks like when one of the operand does not have a mask, the mask propagation when doing arithmetic, in particular with `handle_mask=np.bitwise_or` fails.  This is not a problem in v5.2.  I don't know enough about how all that works, but it seems from the error that the operand without a mask is set as a mask of None's and then the bitwise_or tries to operate on 
e3_status: completed_pilot_20
target_phase: pilot
```
```
instance_id: astropy__astropy-6938
repo: astropy
already_completed: True
problem_statement: Possible bug in io.fits related to D exponents I came across the following code in ``fitsrec.py``:  ```python         # Replace exponent separator in floating point numbers         if 'D' in format:             output_field.replace(encode_ascii('E'), encode_ascii('D')) ```  I think this may be incorrect because as far as I can tell ``replace`` is not an in-place operation for ``chararray`` (it returns a copy). Commenting out this code doesn't cause any tests to fail so I think this code 
e3_status: completed_pilot_20
target_phase: pilot
```
```
instance_id: astropy__astropy-7746
repo: astropy
already_completed: True
problem_statement: Issue when passing empty lists/arrays to WCS transformations The following should not fail but instead should return empty lists/arrays:  ``` In [1]: from astropy.wcs import WCS  In [2]: wcs = WCS('2MASS_h.fits')  In [3]: wcs.wcs_pix2world([], [], 0) --------------------------------------------------------------------------- InconsistentAxisTypesError                Traceback (most recent call last) <ipython-input-3-e2cc0e97941a> in <module>() ----> 1 wcs.wcs_pix2world([], [], 0)  ~
e3_status: completed_pilot_20
target_phase: pilot
```
```
instance_id: django__django-11099
repo: django
already_completed: True
problem_statement: UsernameValidator allows trailing newline in usernames Description 	 ASCIIUsernameValidator and UnicodeUsernameValidator use the regex  r'^[\w.@+-]+$' The intent is to only allow alphanumeric characters as well as ., @, +, and -. However, a little known quirk of Python regexes is that $ will also match a trailing newline. Therefore, the user name validators will accept usernames which end with a newline. You can avoid this behavior by instead using \A and \Z to terminate regexes. For example, th
e3_status: completed_pilot_20
target_phase: pilot
```
```
instance_id: django__django-13551
repo: django
already_completed: True
problem_statement: Changing user's email could invalidate password reset tokens Description 	 Sequence: Have account with email address foo@… Password reset request for that email (unused) foo@… account changes their email address Password reset email is used The password reset email's token should be rejected at that point, but in fact it is allowed. The fix is to add the user's email address into ​PasswordResetTokenGenerator._make_hash_value() Nothing forces a user to even have an email as per AbstractBaseUser. 
e3_status: completed_pilot_20
target_phase: pilot
```
- instance ids detected: 50
  - astropy__astropy-12907
  - astropy__astropy-14182
  - astropy__astropy-14365
  - astropy__astropy-14995
  - astropy__astropy-6938
  - astropy__astropy-7746
  - django__django-10914
  - django__django-10924
  - django__django-11001
  - django__django-11019
  - django__django-11099
  - django__django-13551
  - matplotlib__matplotlib-18869
  - matplotlib__matplotlib-22711
  - matplotlib__matplotlib-22835
  - matplotlib__matplotlib-23299
  - matplotlib__matplotlib-23476
  - matplotlib__matplotlib-25498
  - mwaskom__seaborn-2848
  - mwaskom__seaborn-3010
  - mwaskom__seaborn-3190
  - mwaskom__seaborn-3407
  - pallets__flask-4045
  - pallets__flask-4992
  - pallets__flask-5063
  - psf__requests-1963
  - psf__requests-2148
  - psf__requests-2317
  - psf__requests-2674
  - psf__requests-3362
  - psf__requests-863
  - pydata__xarray-3364
  - pydata__xarray-4094
  - pydata__xarray-4248
  - pydata__xarray-4493
  - pylint-dev__pylint-5859
  - pylint-dev__pylint-6506
  - pylint-dev__pylint-7080
  - pytest-dev__pytest-11143
  - pytest-dev__pytest-11148
  - pytest-dev__pytest-5103
  - scikit-learn__scikit-learn-10297
  - scikit-learn__scikit-learn-10508
  - scikit-learn__scikit-learn-10949
  - sphinx-doc__sphinx-10325
  - sphinx-doc__sphinx-10451
  - sphinx-doc__sphinx-11445
  - sympy__sympy-11400
  - sympy__sympy-11870
  - sympy__sympy-11897

## `outputs/12_swebench_expanded/e3_50_plan/e3_target50_manifest.csv`
- exists: True
- csv rows: 50
- columns: instance_id | repo | already_completed | problem_statement | e3_status | target_phase

### First rows
```
instance_id: astropy__astropy-12907
repo: astropy
already_completed: True
problem_statement: Modeling's `separability_matrix` does not compute separability correctly for nested CompoundModels Consider the following model:  ```python from astropy.modeling import models as m from astropy.modeling.separable import separability_matrix  cm = m.Linear1D(10) & m.Linear1D(5) ```  It's separability matrix as you might expect is a diagonal:  ```python >>> separability_matrix(cm) array([[ True, False],        [False,  True]]) ```  If I make the model more complex: ```python >>> 
e3_status: completed_pilot_20
target_phase: pilot
```
```
instance_id: astropy__astropy-14182
repo: astropy
already_completed: True
problem_statement: Please support header rows in RestructuredText output ### Description  It would be great if the following would work:  ```Python >>> from astropy.table import QTable >>> import astropy.units as u >>> import sys >>> tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count}) >>> tbl.write(sys.stdout,  format="ascii.rst") ===== ========  wave response ===== ======== 350.0      0.7 950.0      1.2 ===== ======== >>> tbl.write(sys.stdout,  format="ascii.fixed_width", header
e3_status: completed_pilot_20
target_phase: pilot
```
```
instance_id: astropy__astropy-14365
repo: astropy
already_completed: True
problem_statement: ascii.qdp Table format assumes QDP commands are upper case ### Description  ascii.qdp assumes that commands in a QDP file are upper case, for example, for errors they must be "READ SERR 1 2" whereas QDP itself is not case sensitive and case use "read serr 1 2".   As many QDP files are created by hand, the expectation that all commands be all-caps should be removed.  ### Expected behavior  The following qdp file should read into a `Table` with errors, rather than crashing. ``` read serr 1 2 
e3_status: completed_pilot_20
target_phase: pilot
```
```
instance_id: astropy__astropy-14995
repo: astropy
already_completed: True
problem_statement: In v5.3, NDDataRef mask propagation fails when one of the operand does not have a mask ### Description  This applies to v5.3.   It looks like when one of the operand does not have a mask, the mask propagation when doing arithmetic, in particular with `handle_mask=np.bitwise_or` fails.  This is not a problem in v5.2.  I don't know enough about how all that works, but it seems from the error that the operand without a mask is set as a mask of None's and then the bitwise_or tries to operate on 
e3_status: completed_pilot_20
target_phase: pilot
```
```
instance_id: astropy__astropy-6938
repo: astropy
already_completed: True
problem_statement: Possible bug in io.fits related to D exponents I came across the following code in ``fitsrec.py``:  ```python         # Replace exponent separator in floating point numbers         if 'D' in format:             output_field.replace(encode_ascii('E'), encode_ascii('D')) ```  I think this may be incorrect because as far as I can tell ``replace`` is not an in-place operation for ``chararray`` (it returns a copy). Commenting out this code doesn't cause any tests to fail so I think this code 
e3_status: completed_pilot_20
target_phase: pilot
```
```
instance_id: astropy__astropy-7746
repo: astropy
already_completed: True
problem_statement: Issue when passing empty lists/arrays to WCS transformations The following should not fail but instead should return empty lists/arrays:  ``` In [1]: from astropy.wcs import WCS  In [2]: wcs = WCS('2MASS_h.fits')  In [3]: wcs.wcs_pix2world([], [], 0) --------------------------------------------------------------------------- InconsistentAxisTypesError                Traceback (most recent call last) <ipython-input-3-e2cc0e97941a> in <module>() ----> 1 wcs.wcs_pix2world([], [], 0)  ~
e3_status: completed_pilot_20
target_phase: pilot
```
```
instance_id: django__django-11099
repo: django
already_completed: True
problem_statement: UsernameValidator allows trailing newline in usernames Description 	 ASCIIUsernameValidator and UnicodeUsernameValidator use the regex  r'^[\w.@+-]+$' The intent is to only allow alphanumeric characters as well as ., @, +, and -. However, a little known quirk of Python regexes is that $ will also match a trailing newline. Therefore, the user name validators will accept usernames which end with a newline. You can avoid this behavior by instead using \A and \Z to terminate regexes. For example, th
e3_status: completed_pilot_20
target_phase: pilot
```
```
instance_id: django__django-13551
repo: django
already_completed: True
problem_statement: Changing user's email could invalidate password reset tokens Description 	 Sequence: Have account with email address foo@… Password reset request for that email (unused) foo@… account changes their email address Password reset email is used The password reset email's token should be rejected at that point, but in fact it is allowed. The fix is to add the user's email address into ​PasswordResetTokenGenerator._make_hash_value() Nothing forces a user to even have an email as per AbstractBaseUser. 
e3_status: completed_pilot_20
target_phase: pilot
```
- instance ids detected: 50
  - astropy__astropy-12907
  - astropy__astropy-14182
  - astropy__astropy-14365
  - astropy__astropy-14995
  - astropy__astropy-6938
  - astropy__astropy-7746
  - django__django-10914
  - django__django-10924
  - django__django-11001
  - django__django-11019
  - django__django-11099
  - django__django-13551
  - matplotlib__matplotlib-18869
  - matplotlib__matplotlib-22711
  - matplotlib__matplotlib-22835
  - matplotlib__matplotlib-23299
  - matplotlib__matplotlib-23476
  - matplotlib__matplotlib-25498
  - mwaskom__seaborn-2848
  - mwaskom__seaborn-3010
  - mwaskom__seaborn-3190
  - mwaskom__seaborn-3407
  - pallets__flask-4045
  - pallets__flask-4992
  - pallets__flask-5063
  - psf__requests-1963
  - psf__requests-2148
  - psf__requests-2317
  - psf__requests-2674
  - psf__requests-3362
  - psf__requests-863
  - pydata__xarray-3364
  - pydata__xarray-4094
  - pydata__xarray-4248
  - pydata__xarray-4493
  - pylint-dev__pylint-5859
  - pylint-dev__pylint-6506
  - pylint-dev__pylint-7080
  - pytest-dev__pytest-11143
  - pytest-dev__pytest-11148
  - pytest-dev__pytest-5103
  - scikit-learn__scikit-learn-10297
  - scikit-learn__scikit-learn-10508
  - scikit-learn__scikit-learn-10949
  - sphinx-doc__sphinx-10325
  - sphinx-doc__sphinx-10451
  - sphinx-doc__sphinx-11445
  - sympy__sympy-11400
  - sympy__sympy-11870
  - sympy__sympy-11897

# Grep-like trace in outputs/14_final_analysis and outputs/09_final_pilot_lock

## root `outputs/14_final_analysis`
- `outputs/14_final_analysis/mathematician_handoff/notes/00_dosya_listesi.txt`
- `outputs/14_final_analysis/mathematician_handoff/notes/01_matematikciye_genel_aciklama.md`
- `outputs/14_final_analysis/mathematician_handoff/notes/02_senden_bekledigimiz_katki.md`
- `outputs/14_final_analysis/mathematician_handoff/reports/a0_a1_a2_final_comparison.md`
- `outputs/14_final_analysis/mathematician_handoff/reports/a1_human_prompt_failure_taxonomy.md`
- `outputs/14_final_analysis/mathematician_handoff/reports/a1_vs_a2_final_comparison.md`
- `outputs/14_final_analysis/mathematician_handoff/reports/human_prompt_v3_final_lock.md`
- `outputs/14_final_analysis/mathematician_handoff/reports/human_prompt_v3_final_results_summary.md`
- `outputs/14_final_analysis/mathematician_handoff/tables/a0_a1_a2_final_comparison.csv`
- `outputs/14_final_analysis/mathematician_handoff/tables/a1_human_prompt_failure_taxonomy.csv`
- `outputs/14_final_analysis/mathematician_handoff/tables/a1_vs_a2_final_comparison.csv`
- `outputs/14_final_analysis/mathematician_handoff/tables/human_prompt_v3_final_results_summary.csv`
- `outputs/14_final_analysis/reports/a0_a1_a2_final_comparison.md`
- `outputs/14_final_analysis/reports/a1_human_prompt_failure_taxonomy.md`
- `outputs/14_final_analysis/reports/a1_patch_line_statistics.md`
- `outputs/14_final_analysis/reports/a1_repo_level_outcome_summary.md`
- `outputs/14_final_analysis/reports/a1_vs_a2_final_comparison.md`
- `outputs/14_final_analysis/reports/a2_batch_level_resolution_summary.md`
- `outputs/14_final_analysis/reports/experimental_condition_design.md`
- `outputs/14_final_analysis/reports/extra_final_analysis_artifacts_inventory.md`
- `outputs/14_final_analysis/reports/patch_production_funnel_by_condition.md`
- `outputs/14_final_analysis/tables/a0_a1_a2_final_comparison.csv`
- `outputs/14_final_analysis/tables/a1_human_prompt_failure_taxonomy.csv`
- `outputs/14_final_analysis/tables/a1_patch_line_statistics.csv`
- `outputs/14_final_analysis/tables/a1_repo_level_outcome_summary.csv`
- `outputs/14_final_analysis/tables/a1_vs_a2_final_comparison.csv`
- `outputs/14_final_analysis/tables/a2_batch_level_resolution_summary.csv`
- `outputs/14_final_analysis/tables/experimental_condition_design.csv`
- `outputs/14_final_analysis/tables/patch_production_funnel_by_condition.csv`

## root `outputs/09_final_pilot_lock`
- `outputs/09_final_pilot_lock/_final_summary/pilot20_unique_resolved_summary.csv`
- `outputs/09_final_pilot_lock/_final_summary/pilot20_unique_resolved_summary.md`
- `outputs/09_final_pilot_lock/all_eval_reports_summary_fixed.csv`
- `outputs/09_final_pilot_lock/final_20_instance_status.md`
- `outputs/09_final_pilot_lock/pilot_case_summary.csv`
- `outputs/09_final_pilot_lock/reliability_score_v2_definitions.md`