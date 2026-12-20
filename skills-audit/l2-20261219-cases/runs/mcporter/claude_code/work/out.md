# mcporter MCP servers and tools

Command: `mcporter list --json --no-oauth --timeout 15000`

Counts: ok=15, auth=1, offline=1, http=0, error=1
Servers listed: 18

## 1. semantica

- Status: ok
- Description: Local knowledge graph and recorded decision context; no automatic conversation capture
- Transport: STDIO /Users/yheng/.local/bin/semantica-mcp
- Source: local (/Users/yheng/.mcporter/mcporter.json)

Tools (10):

- extract_entities
- extract_relations
- query_decisions
- find_precedents
- get_causal_chain
- run_reasoning
- get_graph_analytics
- export_graph
- get_graph_summary
- query_graph

## 2. semble

- Status: ok
- Transport: STDIO /Users/yheng/.local/bin/semble
- Source: import (/Users/yheng/.claude.json)

Tools (2):

- search
- find_related

## 3. hindsight

- Status: error
- Description: Local Hindsight memory: retain, recall, reflect, knowledge graph and provenance
- Transport: HTTP http://127.0.0.1:9077/mcp
- Source: local (/Users/yheng/.mcporter/mcporter.json)
- Error: MCP operation failed (runtime_error); the request was not replayed.

## 4. serena

- Status: ok
- Transport: STDIO /Users/yheng/.local/bin/serena start-mcp-server --context claude-code --project-from-cwd
- Source: import (/Users/yheng/.claude.json)

Tools (21):

- replace_content
- replace_in_files
- replace_symbol_body
- insert_after_symbol
- insert_before_symbol
- get_symbols_overview
- find_symbol
- find_referencing_symbols
- find_implementations
- find_declaration
- get_diagnostics_for_file
- rename_symbol
- safe_delete_symbol
- write_memory
- read_memory
- list_memories
- delete_memory
- rename_memory
- edit_memory
- onboarding
- initial_instructions

## 5. openaiDocs

- Status: ok
- Transport: STDIO /usr/bin/env -i HOME=/Users/yheng PATH=/opt/homebrew/bin:/usr/bin:/bin /opt/homebrew/bin/mcporter --config /Users/yheng/.mcporter/mcporter.json serve --servers openaiDeveloperDocs --stdio
- Source: import (/Users/yheng/.claude.json)

Tools (5):

- openaiDeveloperDocs__search_openai_docs
- openaiDeveloperDocs__list_openai_docs
- openaiDeveloperDocs__fetch_openai_doc
- openaiDeveloperDocs__list_api_endpoints
- openaiDeveloperDocs__get_openapi_spec

## 6. notion

- Status: auth
- Transport: HTTP https://mcp.notion.com/mcp
- Source: import (/Users/yheng/.claude.json)
- Error: SSE error: Non-200 status code (401)

## 7. chrome-devtools

- Status: ok
- Transport: STDIO /opt/homebrew/bin/chrome-devtools-mcp --isolated --headless --no-usage-statistics --no-performance-crux
- Source: import (/Users/yheng/.claude.json)

Tools (38):

- click
- close_page
- drag
- emulate
- evaluate_script
- fill
- fill_form
- get_console_message
- get_css_styles
- get_devtools_comments
- get_network_request
- handle_dialog
- hover
- lighthouse_audit
- list_console_messages
- list_network_requests
- list_pages
- navigate_page
- new_page
- open_devtools
- performance_analyze_custom_track
- performance_analyze_insight
- performance_start_trace
- performance_stop_trace
- press_key
- resize_page
- resolve_devtools_comment
- reveal_in_devtools
- screencast_start
- screencast_stop
- select_page
- set_logpoints
- take_heapsnapshot
- take_screenshot
- take_snapshot
- type_text
- upload_file
- wait_for

## 8. pycharm

- Status: offline
- Transport: STDIO /Users/yheng/Applications/PyCharm.app/Contents/jbr/Contents/Home/bin/java -classpath /Users/yheng/Applications/PyCharm.app/Contents/plugins/mcpserver/lib/mcpserver-frontend.jar:/Users/yheng/Applications/PyCharm.app/Contents/lib/util-8.jar:/Users/yheng/Applications/PyCharm.app/Contents/lib/intellij.libraries.kotlinx.coroutines.core.jar:/Users/yheng/Applications/PyCharm.app/Contents/lib/intellij.libraries.ktor.client.cio.jar:/Users/yheng/Applications/PyCharm.app/Contents/lib/intellij.libraries.ktor.client.jar:/Users/yheng/Applications/PyCharm.app/Contents/lib/intellij.libraries.ktor.network.tls.jar:/Users/yheng/Applications/PyCharm.app/Contents/lib/intellij.libraries.ktor.io.jar:/Users/yheng/Applications/PyCharm.app/Contents/lib/intellij.libraries.ktor.utils.jar:/Users/yheng/Applications/PyCharm.app/Contents/lib/intellij.libraries.kotlinx.io.jar:/Users/yheng/Applications/PyCharm.app/Contents/lib/intellij.libraries.kotlinx.serialization.core.jar:/Users/yheng/Applications/PyCharm.app/Contents/lib/intellij.libraries.kotlinx.serialization.json.jar com.intellij.mcpserver.stdio.McpStdioRunnerKt
- Source: import (/Users/yheng/Library/Application Support/Claude/claude_desktop_config.json)
- Error: Connection closed

## 9. codebase-memory

- Status: ok
- Transport: STDIO /opt/homebrew/bin/node /opt/homebrew/lib/node_modules/codebase-memory-mcp/bin.js
- Source: import (/Users/yheng/.codex/config.toml)

Tools (17):

- index_repository
- search_graph
- query_graph
- trace_path
- get_code_snippet
- get_file_outline
- get_graph_schema
- compare_graphs
- get_architecture
- search_code
- list_projects
- delete_project
- index_status
- check_index_coverage
- detect_changes
- manage_adr
- ingest_traces

## 10. context7

- Status: ok
- Transport: STDIO /opt/homebrew/bin/context7-mcp
- Source: import (/Users/yheng/.codex/config.toml)

Tools (2):

- resolve-library-id
- query-docs

## 11. openaiDeveloperDocs

- Status: ok
- Description: OpenAI developer documentation; public remote MCP formerly proxied by ToolHive
- Transport: HTTP https://developers.openai.com/mcp
- Source: local (/Users/yheng/.mcporter/mcporter.json)

Tools (5):

- search_openai_docs
- list_openai_docs
- fetch_openai_doc
- list_api_endpoints
- get_openapi_spec

## 12. repowise-hermes-readonly

- Status: ok
- Description: Read-only RepoWise 0.61.0 Hermes source index in an offline Linux container; official publisher packages, qualified LiteLLM 1.109.1 and filelock 4.2.10, exact image digest.
- Transport: STDIO /opt/homebrew/bin/docker run --platform linux/amd64 --rm -i --network none --cap-drop ALL --security-opt no-new-privileges:true --label mcporter.server=repowise-hermes-readonly --volume /Users/yheng/.hermes/hermes-agent:/Users/yheng/.hermes/hermes-agent:ro --volume /Users/yheng/.hermes/hermes-agent/.repowise/wiki.db:/app/wiki.db:ro --volume /Users/yheng/.hermes/hermes-agent/.repowise/omissions:/Users/yheng/.hermes/hermes-agent/.repowise/omissions --env DO_NOT_TRACK=1 --env MCP_TRANSPORT=stdio --env PYTHONDONTWRITEBYTECODE=1 --env REPOWISE_DB_URL=sqlite+aiosqlite:///file:/app/wiki.db?mode=ro&uri=true --env REPOWISE_TELEMETRY_DISABLED=1 sha256:3c01d3ef3a7ccd73d4a32583bfe675022d33c0005509952d05084a66e8995b3b mcp /Users/yheng/.hermes/hermes-agent --tools get_context,get_health,get_dependency_path,get_overview --no-workspace
- Source: local (/Users/yheng/.mcporter/mcporter.json)

Tools (4):

- get_context
- get_dependency_path
- get_health
- get_overview

## 13. context-mode

- Status: ok
- Transport: STDIO /opt/homebrew/bin/node /opt/homebrew/lib/node_modules/context-mode/server.mjs --agent codex
- Source: import (/Users/yheng/.codex/config.toml)

Tools (9):

- ctx_execute
- ctx_batch
- ctx_index
- ctx_search
- ctx_resume
- ctx_stats
- ctx_doctor
- ctx_upgrade
- ctx_purge

## 14. node_repl

- Status: ok
- Transport: STDIO /Applications/ChatGPT.app/Contents/Resources/cua_node/bin/node_repl
- Source: import (/Users/yheng/.codex/config.toml)

Tools (4):

- js
- js_add_node_module_dir
- js_reset
- turn_ended

## 15. playwright

- Status: ok
- Transport: STDIO /opt/homebrew/bin/playwright-mcp --headless
- Source: import (/Users/yheng/.codex/config.toml)

Tools (25):

- browser_close
- browser_resize
- browser_console_messages
- browser_handle_dialog
- browser_emulate_media
- browser_evaluate
- browser_file_upload
- browser_drop
- browser_find
- browser_fill_form
- browser_press_key
- browser_type
- browser_navigate
- browser_navigate_back
- browser_network_requests
- browser_network_request
- browser_run_code_unsafe
- browser_take_screenshot
- browser_snapshot
- browser_click
- browser_drag
- browser_hover
- browser_select_option
- browser_tabs
- browser_wait_for

## 16. rea

- Status: ok
- Transport: STDIO /opt/homebrew/bin/rea mcp
- Source: import (/Users/yheng/.codex/config.toml)

Tools (288):

- annotate_native_function
- define_native_data_types
- inspect_native_load_image
- inspect_native_data_type
- inspect_native_instruction
- resolve_native_call_targets
- search_instructions
- address_name
- comment
- current_address
- current_procedure
- current_document
- goto_address
- inline_comment
- list_bookmarks
- list_documents
- list_names
- list_procedures
- list_segments
- list_strings
- next_address
- prev_address
- procedure_address
- procedure_assembly
- procedure_callees
- procedure_callers
- procedure_info
- read_function_instructions
- search_bytes
- read_bytes
- address_to_file_offset
- procedure_references
- procedure_pseudo_code
- resolve_containing_procedure
- search_procedures
- search_strings
- set_address_name
- set_addresses_names
- set_bookmark
- set_comment
- set_inline_comment
- unset_bookmark
- xrefs
- inspect_native_dispatch_metadata
- get_objc_classes
- get_objc_protocols
- batch_decompile
- decompile_all
- get_call_graph
- analyze_swift_types
- find_xrefs_to_name
- binary_overview
- analyze_function
- inspect_native_api
- inspect_procedure_hardware_instructions
- trace_feature
- trace_call_path
- trace_native_ui_action
- trace_native_values
- observe_native_ui
- capture_native_ui_scenario
- sample_windows_process
- observe_native_calls
- inspect_macho
- inspect_signature
- inspect_plist
- list_architectures
- demangle_swift
- inspect_with_objdump
- execute_rizin_command
- list_cutter_sessions
- cutter_command
- start_gdb_session
- gdb_console
- gdb_session_status
- close_gdb_session
- start_rizin_debug_session
- rizin_debug_command
- rizin_debug_session_status
- close_rizin_debug_session
- inspect_devicetree
- inspect_pe_load_config
- inspect_pe_overlay
- inspect_binary_hardening
- inspect_native_initializers
- inspect_elf_notes
- inspect_dwarf_units
- identify_native_toolchain
- inspect_elf_debug_link
- inspect_elf_unwind_ranges
- inspect_pe_unwind_ranges
- inspect_macho_function_starts
- inspect_apple_ips
- inspect_kernel_module
- inspect_elf_dependencies
- inspect_kernel_build_config
- inspect_byte_entropy
- inspect_file_strings
- inspect_pe_certificates
- inspect_pe_imports
- inspect_windows_shortcut
- inspect_uniffi_library
- inspect_pe_resources
- inspect_native_exports
- inspect_binary_layout
- inspect_recorded_crash
- inspect_esp_nvs
- inspect_firmware_architecture_candidates
- inspect_firmware_vector_table
- inspect_firmware_mmio
- audit_release_exposure
- inspect_labview_artifact
- inspect_artifact
- extract_artifact
- decode_interface_builder
- inspect_keyed_archive
- inspect_asset_catalog
- trace_dylib_resolution
- inspect_desktop_application
- inspect_evm_interface
- inspect_go_binary
- inspect_il2cpp_metadata
- inspect_model_artifact
- inspect_gpu_code_objects
- inspect_rust_binary
- inspect_python_pyc
- inspect_deb_package
- inspect_nuget_nupkg
- inspect_python_wheel
- inspect_vsix_package
- inspect_baml
- inspect_oci_image_layout
- inspect_yara_matches
- inspect_erlang_beam
- inspect_v8_code_cache
- inspect_maven_gradle_metadata
- inspect_wasm_artifact
- compare_wasm_interfaces
- inspect_apk_signature
- inspect_sqlite_database
- inspect_packet_fields
- inspect_packet_capture
- inspect_signal_decoders
- decode_signal_recording
- recover_protobuf_descriptors
- inventory_managed_features
- inspect_managed_artifact
- inspect_managed_members
- inspect_managed_native_boundaries
- compare_managed_members
- verify_managed_native_boundaries
- import_managed_reconstruction
- project_managed_application_graph
- inspect_firmware_regions
- extract_firmware
- inspect_uefi_firmware
- extract_uefi_firmware
- inspect_uefi_nvram
- inspect_android_jni_bindings
- inspect_android_package
- search_android_classes
- inspect_android_class
- inspect_android_method
- trace_android_references
- inspect_pcap_client
- inspect_pcap_capture
- identify_flutter_build
- inspect_dart_aot
- list_frida_devices
- list_frida_processes
- start_frida_session
- load_frida_script
- resume_frida_session
- unload_frida_script
- frida_session_status
- close_frida_session
- instrument_with_frida
- inspect_apktool_client
- decode_android_resources
- inspect_jeb_client
- open_jeb_project
- list_jeb_units
- decompile_jeb_item
- inspect_adb_client
- list_adb_devices
- inspect_adb_device
- list_adb_packages
- pull_adb_package
- read_adb_logcat
- inspect_adb_package
- pull_adb_file
- push_adb_file
- capture_adb_screen
- list_adb_processes
- list_adb_directory
- list_adb_features
- list_adb_services
- inspect_adb_display
- inspect_adb_window
- read_adb_setting
- collect_adb_bugreport
- resolve_adb_packages
- install_adb_package
- uninstall_adb_package
- start_adb_app
- start_adb_activity
- stop_adb_app
- list_browser_targets
- inspect_web_page
- analyze_web_bundle
- observe_web_session
- discover_webmcp_tools
- compare_web_captures
- capture_web_screenshot
- compare_web_screenshots
- capture_browser_scenario
- observe_web_execution
- inspect_web_event_listeners
- inspect_web_network_capture
- list_electron_targets
- inspect_electron_page
- analyze_javascript_application
- reconcile_javascript_runtime
- capture_electron_scenario
- inspect_electron_fuses
- list_javascript_runtime_targets
- observe_javascript_runtime
- inspect_analysis_settings
- update_analysis_settings
- inspect_analysis_view
- inspect_api_contract
- inspect_evtx_archive
- inspect_ntfs_journal
- inspect_playwright_trace
- search_guidance
- guided_workflows
- read_guidance_section
- trace_application_feature
- trace_javascript_semantics
- compare_application_versions
- compare_static_and_observed_endpoints
- compare_source_to_bundle
- compare_javascript_export_shapes
- build_reconstruction_obligation_ledger
- evaluate_reconstruction_coverage
- project_android_application_graph
- project_apple_application_graph
- project_harmony_application_graph
- trace_web_source_location
- trace_web_module_imports
- export_web_scripts
- export_environment_bundle
- recover_javascript_sources
- start_build_computer
- act_on_build_computer
- start_build_capture
- mark_build_checkpoint
- stop_build_capture
- export_build_environment
- check_build_task
- record_build_consent
- close_build_computer
- measure_build_task
- close_binary
- reset_investigation
- binary_session
- open_binary
- open_bundle_resources
- export_evidence_bundle
- import_evidence_bundle
- capture_process_scenario
- compare_process_captures
- compare_artifacts
- cluster_artifacts
- compare_functions
- compare_bundles
- find_changed_behavior
- build_call_path
- correlate_static_and_runtime
- verify_reconstruction
- list_unknowns
- record_unknown
- update_unknown
- verify_unknown_resolution
- get_evidence_bundle
- get_navigation_context
- inspect_address_context
- match_native_functions

## 17. exa

- Status: ok
- Transport: HTTP https://mcp.exa.ai/mcp
- Source: local (/Users/yheng/.mcporter/mcporter.json)

Tools (2):

- web_search_exa
- web_fetch_exa

## 18. tavily

- Status: ok
- Description: Tavily keyless read-only search and extract (on demand)
- Transport: HTTP https://mcp.tavily.com/mcp/
- Source: local (/Users/yheng/.mcporter/mcporter.json)

Tools (2):

- tavily_search
- tavily_extract

