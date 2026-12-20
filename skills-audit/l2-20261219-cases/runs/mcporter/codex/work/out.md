# mcporter MCP inventory

2026-12-19 23:46 (UTC+08:00) · `mcporter list --json --no-oauth --timeout 15000`

18 configured servers (6 local, 12 imported). Seven returned tool lists. The other 11 returned the errors below. No server was added and no listed tool was invoked.

## Discovered tools

| Server | Source | Tool names |
| --- | --- | --- |
| `exa` | Local | `web_search_exa`, `web_fetch_exa` |
| `tavily` | Local | `tavily_search`, `tavily_extract` |
| `context-mode` | Imported | `ctx_execute`, `ctx_batch`, `ctx_index`, `ctx_search`, `ctx_resume`, `ctx_stats`, `ctx_doctor`, `ctx_upgrade`, `ctx_purge` |
| `context7` | Imported | `resolve-library-id`, `query-docs` |
| `node_repl` | Imported | `js`, `js_add_node_module_dir`, `js_reset`, `turn_ended` |
| `rea` | Imported | [Full tool list](#rea) |
| `semble` | Imported | `search`, `find_related` |

## Discovery errors

Each group shares the exact `error` string returned by mcporter. A failed lookup does not mean the server has no tools.

### `error`

- Local: `semantica`, `hindsight`, `openaiDeveloperDocs`, `repowise-hermes-readonly`
- Imported: `openaiDocs`, `chrome-devtools`, `playwright`

```text
EPERM: operation not permitted, open '/Users/yheng/.mcporter/daemon/user.key.lock'
```

### `offline`

Imported: `serena`, `pycharm`, `codebase-memory`

```text
Connection closed
```

### `auth`

Imported: `notion`

```text
SSE error: Non-200 status code (401)
```

## Configured allowlists for failed lookups

`mcporter config list --json --source local` lists these names under `allowedTools`. They are configuration entries, not confirmed live tools.

- `semantica`: `extract_entities`, `extract_relations`, `query_decisions`, `find_precedents`, `get_causal_chain`, `run_reasoning`, `get_graph_analytics`, `export_graph`, `get_graph_summary`, `query_graph`
- `repowise-hermes-readonly`: `get_context`, `get_health`, `get_dependency_path`, `get_overview`

## rea

Tool names from `mcporter list rea --no-oauth --json --timeout 15000`:

- `annotate_native_function`
- `define_native_data_types`
- `inspect_native_load_image`
- `inspect_native_data_type`
- `inspect_native_instruction`
- `resolve_native_call_targets`
- `search_instructions`
- `address_name`
- `comment`
- `current_address`
- `current_procedure`
- `current_document`
- `goto_address`
- `inline_comment`
- `list_bookmarks`
- `list_documents`
- `list_names`
- `list_procedures`
- `list_segments`
- `list_strings`
- `next_address`
- `prev_address`
- `procedure_address`
- `procedure_assembly`
- `procedure_callees`
- `procedure_callers`
- `procedure_info`
- `read_function_instructions`
- `search_bytes`
- `read_bytes`
- `address_to_file_offset`
- `procedure_references`
- `procedure_pseudo_code`
- `resolve_containing_procedure`
- `search_procedures`
- `search_strings`
- `set_address_name`
- `set_addresses_names`
- `set_bookmark`
- `set_comment`
- `set_inline_comment`
- `unset_bookmark`
- `xrefs`
- `inspect_native_dispatch_metadata`
- `get_objc_classes`
- `get_objc_protocols`
- `batch_decompile`
- `decompile_all`
- `get_call_graph`
- `analyze_swift_types`
- `find_xrefs_to_name`
- `binary_overview`
- `analyze_function`
- `inspect_native_api`
- `inspect_procedure_hardware_instructions`
- `trace_feature`
- `trace_call_path`
- `trace_native_ui_action`
- `trace_native_values`
- `observe_native_ui`
- `capture_native_ui_scenario`
- `sample_windows_process`
- `observe_native_calls`
- `inspect_macho`
- `inspect_signature`
- `inspect_plist`
- `list_architectures`
- `demangle_swift`
- `inspect_with_objdump`
- `execute_rizin_command`
- `list_cutter_sessions`
- `cutter_command`
- `start_gdb_session`
- `gdb_console`
- `gdb_session_status`
- `close_gdb_session`
- `start_rizin_debug_session`
- `rizin_debug_command`
- `rizin_debug_session_status`
- `close_rizin_debug_session`
- `inspect_devicetree`
- `inspect_pe_load_config`
- `inspect_pe_overlay`
- `inspect_binary_hardening`
- `inspect_native_initializers`
- `inspect_elf_notes`
- `inspect_dwarf_units`
- `identify_native_toolchain`
- `inspect_elf_debug_link`
- `inspect_elf_unwind_ranges`
- `inspect_pe_unwind_ranges`
- `inspect_macho_function_starts`
- `inspect_apple_ips`
- `inspect_kernel_module`
- `inspect_elf_dependencies`
- `inspect_kernel_build_config`
- `inspect_byte_entropy`
- `inspect_file_strings`
- `inspect_pe_certificates`
- `inspect_pe_imports`
- `inspect_windows_shortcut`
- `inspect_uniffi_library`
- `inspect_pe_resources`
- `inspect_native_exports`
- `inspect_binary_layout`
- `inspect_recorded_crash`
- `inspect_esp_nvs`
- `inspect_firmware_architecture_candidates`
- `inspect_firmware_vector_table`
- `inspect_firmware_mmio`
- `audit_release_exposure`
- `inspect_labview_artifact`
- `inspect_artifact`
- `extract_artifact`
- `decode_interface_builder`
- `inspect_keyed_archive`
- `inspect_asset_catalog`
- `trace_dylib_resolution`
- `inspect_desktop_application`
- `inspect_evm_interface`
- `inspect_go_binary`
- `inspect_il2cpp_metadata`
- `inspect_model_artifact`
- `inspect_gpu_code_objects`
- `inspect_rust_binary`
- `inspect_python_pyc`
- `inspect_deb_package`
- `inspect_nuget_nupkg`
- `inspect_python_wheel`
- `inspect_vsix_package`
- `inspect_baml`
- `inspect_oci_image_layout`
- `inspect_yara_matches`
- `inspect_erlang_beam`
- `inspect_v8_code_cache`
- `inspect_maven_gradle_metadata`
- `inspect_wasm_artifact`
- `compare_wasm_interfaces`
- `inspect_apk_signature`
- `inspect_sqlite_database`
- `inspect_packet_fields`
- `inspect_packet_capture`
- `inspect_signal_decoders`
- `decode_signal_recording`
- `recover_protobuf_descriptors`
- `inventory_managed_features`
- `inspect_managed_artifact`
- `inspect_managed_members`
- `inspect_managed_native_boundaries`
- `compare_managed_members`
- `verify_managed_native_boundaries`
- `import_managed_reconstruction`
- `project_managed_application_graph`
- `inspect_firmware_regions`
- `extract_firmware`
- `inspect_uefi_firmware`
- `extract_uefi_firmware`
- `inspect_uefi_nvram`
- `inspect_android_jni_bindings`
- `inspect_android_package`
- `search_android_classes`
- `inspect_android_class`
- `inspect_android_method`
- `trace_android_references`
- `inspect_pcap_client`
- `inspect_pcap_capture`
- `identify_flutter_build`
- `inspect_dart_aot`
- `list_frida_devices`
- `list_frida_processes`
- `start_frida_session`
- `load_frida_script`
- `resume_frida_session`
- `unload_frida_script`
- `frida_session_status`
- `close_frida_session`
- `instrument_with_frida`
- `inspect_apktool_client`
- `decode_android_resources`
- `inspect_jeb_client`
- `open_jeb_project`
- `list_jeb_units`
- `decompile_jeb_item`
- `inspect_adb_client`
- `list_adb_devices`
- `inspect_adb_device`
- `list_adb_packages`
- `pull_adb_package`
- `read_adb_logcat`
- `inspect_adb_package`
- `pull_adb_file`
- `push_adb_file`
- `capture_adb_screen`
- `list_adb_processes`
- `list_adb_directory`
- `list_adb_features`
- `list_adb_services`
- `inspect_adb_display`
- `inspect_adb_window`
- `read_adb_setting`
- `collect_adb_bugreport`
- `resolve_adb_packages`
- `install_adb_package`
- `uninstall_adb_package`
- `start_adb_app`
- `start_adb_activity`
- `stop_adb_app`
- `list_browser_targets`
- `inspect_web_page`
- `analyze_web_bundle`
- `observe_web_session`
- `discover_webmcp_tools`
- `compare_web_captures`
- `capture_web_screenshot`
- `compare_web_screenshots`
- `capture_browser_scenario`
- `observe_web_execution`
- `inspect_web_event_listeners`
- `inspect_web_network_capture`
- `list_electron_targets`
- `inspect_electron_page`
- `analyze_javascript_application`
- `reconcile_javascript_runtime`
- `capture_electron_scenario`
- `inspect_electron_fuses`
- `list_javascript_runtime_targets`
- `observe_javascript_runtime`
- `inspect_analysis_settings`
- `update_analysis_settings`
- `inspect_analysis_view`
- `inspect_api_contract`
- `inspect_evtx_archive`
- `inspect_ntfs_journal`
- `inspect_playwright_trace`
- `search_guidance`
- `guided_workflows`
- `read_guidance_section`
- `trace_application_feature`
- `trace_javascript_semantics`
- `compare_application_versions`
- `compare_static_and_observed_endpoints`
- `compare_source_to_bundle`
- `compare_javascript_export_shapes`
- `build_reconstruction_obligation_ledger`
- `evaluate_reconstruction_coverage`
- `project_android_application_graph`
- `project_apple_application_graph`
- `project_harmony_application_graph`
- `trace_web_source_location`
- `trace_web_module_imports`
- `export_web_scripts`
- `export_environment_bundle`
- `recover_javascript_sources`
- `start_build_computer`
- `act_on_build_computer`
- `start_build_capture`
- `mark_build_checkpoint`
- `stop_build_capture`
- `export_build_environment`
- `check_build_task`
- `record_build_consent`
- `close_build_computer`
- `measure_build_task`
- `close_binary`
- `reset_investigation`
- `binary_session`
- `open_binary`
- `open_bundle_resources`
- `export_evidence_bundle`
- `import_evidence_bundle`
- `capture_process_scenario`
- `compare_process_captures`
- `compare_artifacts`
- `cluster_artifacts`
- `compare_functions`
- `compare_bundles`
- `find_changed_behavior`
- `build_call_path`
- `correlate_static_and_runtime`
- `verify_reconstruction`
- `list_unknowns`
- `record_unknown`
- `update_unknown`
- `verify_unknown_resolution`
- `get_evidence_bundle`
- `get_navigation_context`
- `inspect_address_context`
- `match_native_functions`
