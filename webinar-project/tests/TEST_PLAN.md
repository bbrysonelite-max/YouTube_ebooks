# Test Plan - Webinar-to-Ebook Automation System

## Overview

This document outlines the complete testing strategy for the webinar-to-ebook automation system. Testing ensures the system meets all functional and non-functional requirements before production deployment.

---

## Test Strategy

### Testing Levels

1. **Unit Tests**: Test individual components in isolation
2. **Integration Tests**: Test component interactions
3. **System Tests**: Test end-to-end workflows
4. **Acceptance Tests**: Validate against PRD requirements

### Testing Principles

- **Test-First Approach**: Tests define expected behavior
- **Isolation**: Tests don't depend on each other
- **Repeatability**: Tests produce same results every time
- **Coverage Target**: 80%+ code coverage
- **Automation**: All tests automated with pytest

---

## Unit Tests

### Models (`test_models.py`) ✅

**Purpose**: Validate all dataclasses, enums, and validation logic

**Test Cases**:
- ✅ `test_extracted_email_valid` - Valid email passes validation
- ✅ `test_extracted_email_low_confidence` - Low confidence fails
- ✅ `test_extracted_email_noreply` - Noreply emails filtered
- ✅ `test_extracted_email_invalid_status` - Invalid status fails
- ✅ `test_video_record_creation` - Video record created correctly
- ✅ `test_video_record_has_valid_email` - Email validation works
- ✅ `test_video_record_is_processable` - Processability check works
- ✅ `test_video_record_too_short` - Duration validation works
- ✅ `test_video_record_low_quality` - Quality score validation works
- ✅ `test_audio_file_size_calculation` - Size conversion correct
- ✅ `test_audio_file_validation` - File validation works
- ✅ `test_audio_file_missing` - Missing file detected
- ✅ `test_transcription_result_length` - Text length calculated
- ✅ `test_transcription_result_sufficient` - Sufficiency check works
- ✅ `test_transcription_result_insufficient_words` - Word count validated
- ✅ `test_transcription_result_insufficient_segments` - Segment count validated
- ✅ `test_pdf_file_size_calculation` - PDF size calculated
- ✅ `test_pdf_file_validation` - PDF validation works
- ✅ `test_generated_pdfs_total_size` - Total size calculated
- ✅ `test_generated_pdfs_both_valid` - Both PDFs validated
- ✅ `test_processing_job_duration` - Duration calculated
- ✅ `test_processing_job_incomplete` - Incomplete job handled
- ✅ `test_processing_step_duration` - Step duration calculated
- ✅ `test_processing_status_enum` - Enum values correct
- ✅ `test_video_status_enum` - Enum values correct
- ✅ `test_email_delivery_status_enum` - Enum values correct
- ✅ `test_error_category_enum` - Enum values correct

**Coverage**: 95% of models module

---

### Email Extraction (`test_email_extraction.py`)

**Purpose**: Validate email extraction from text

**Test Cases**:
- ⏳ `test_extract_email_from_description` - Extract from description
- ⏳ `test_extract_multiple_emails` - Handle multiple emails
- ⏳ `test_filter_noreply_emails` - Filter system emails
- ⏳ `test_email_confidence_scoring` - Confidence calculated
- ⏳ `test_validate_email_format` - RFC 5322 validation
- ⏳ `test_extract_from_empty_text` - Handle empty input
- ⏳ `test_extract_from_malformed_text` - Handle malformed input

**Coverage Target**: 85%

---

### Audio Download (`test_audio_download.py`)

**Purpose**: Validate yt-dlp integration

**Test Cases**:
- ⏳ `test_download_audio_success` - Successful download
- ⏳ `test_download_audio_invalid_url` - Invalid URL handled
- ⏳ `test_download_audio_private_video` - Private video handled
- ⏳ `test_audio_format_conversion` - MP3 conversion works
- ⏳ `test_audio_quality_settings` - Quality settings applied
- ⏳ `test_cleanup_temp_files` - Temp files cleaned up
- ⏳ `test_download_timeout` - Timeout handled gracefully

**Coverage Target**: 80%

**Mocking**: Mock yt-dlp to avoid actual downloads

---

### Transcription (`test_transcription.py`)

**Purpose**: Validate OpenAI Whisper API integration

**Test Cases**:
- ⏳ `test_transcribe_audio_success` - Successful transcription
- ⏳ `test_transcribe_invalid_audio` - Invalid audio handled
- ⏳ `test_transcribe_large_file` - Large file splitting works
- ⏳ `test_transcribe_language_detection` - Language detected
- ⏳ `test_transcribe_timestamped_segments` - Segments created
- ⏳ `test_transcription_api_error` - API error handled
- ⏳ `test_transcription_rate_limit` - Rate limiting works

**Coverage Target**: 85%

**Mocking**: Mock OpenAI API responses

---

### Content Generation (`test_content_generation.py`)

**Purpose**: Validate Claude API integration

**Test Cases**:
- ⏳ `test_generate_ebook_success` - Ebook generated
- ⏳ `test_generate_guide_success` - Guide generated
- ⏳ `test_ebook_minimum_length` - Length requirements met
- ⏳ `test_guide_insights_count` - 10 insights generated
- ⏳ `test_content_quality_check` - Quality validated
- ⏳ `test_markdown_formatting` - Markdown correct
- ⏳ `test_api_error_handling` - API errors handled
- ⏳ `test_token_usage_tracking` - Tokens counted

**Coverage Target**: 85%

**Mocking**: Mock Claude API responses

---

### PDF Rendering (`test_pdf_rendering.py`)

**Purpose**: Validate WeasyPrint integration

**Test Cases**:
- ⏳ `test_render_ebook_pdf` - Ebook PDF rendered
- ⏳ `test_render_guide_pdf` - Guide PDF rendered
- ⏳ `test_pdf_styling` - Styles applied correctly
- ⏳ `test_pdf_page_count` - Page count accurate
- ⏳ `test_pdf_file_size` - File size reasonable
- ⏳ `test_markdown_to_html` - Markdown converted
- ⏳ `test_invalid_markdown` - Invalid markdown handled

**Coverage Target**: 80%

---

### Email Delivery (`test_email_delivery.py`)

**Purpose**: Validate SendGrid API integration

**Test Cases**:
- ⏳ `test_send_email_success` - Email sent successfully
- ⏳ `test_email_with_attachments` - Attachments work
- ⏳ `test_email_personalization` - Personalization works
- ⏳ `test_invalid_email_address` - Invalid email handled
- ⏳ `test_attachment_size_limit` - Size limit enforced
- ⏳ `test_rate_limiting` - Rate limiting works
- ⏳ `test_bounce_handling` - Bounces handled

**Coverage Target**: 85%

**Mocking**: Mock SendGrid API

---

### Error Handling (`test_error_handling.py`)

**Purpose**: Validate error classification and retry logic

**Test Cases**:
- ⏳ `test_error_classification` - Errors classified correctly
- ⏳ `test_retry_exponential_backoff` - Backoff works
- ⏳ `test_max_retry_attempts` - Max attempts enforced
- ⏳ `test_recoverable_errors` - Recoverable errors retry
- ⏳ `test_fatal_errors` - Fatal errors don't retry
- ⏳ `test_error_logging` - Errors logged correctly

**Coverage Target**: 90%

---

## Integration Tests

### End-to-End Pipeline (`test_pipeline_integration.py`)

**Purpose**: Test full processing pipeline

**Test Cases**:
- ⏳ `test_complete_pipeline_success` - Full pipeline works
- ⏳ `test_pipeline_with_failures` - Partial failures handled
- ⏳ `test_pipeline_state_persistence` - State persists
- ⏳ `test_pipeline_cleanup` - Cleanup works

**Coverage Target**: 70%

**Approach**: Use mocked external APIs, real file operations

---

### Batch Processing (`test_batch_processing.py`)

**Purpose**: Test batch job handling

**Test Cases**:
- ⏳ `test_batch_processing_10_videos` - 10 videos processed
- ⏳ `test_batch_progress_tracking` - Progress tracked
- ⏳ `test_batch_partial_failures` - Continues on failures
- ⏳ `test_batch_metrics_calculation` - Metrics calculated

**Coverage Target**: 75%

---

### Configuration (`test_configuration.py`)

**Purpose**: Test configuration loading

**Test Cases**:
- ⏳ `test_load_config_from_env` - .env loaded correctly
- ⏳ `test_missing_required_keys` - Missing keys detected
- ⏳ `test_config_validation` - Config validated
- ⏳ `test_default_values` - Defaults applied

**Coverage Target**: 90%

---

## System Tests

### End-to-End Test with Real Data (`test_e2e_real.py`)

**Purpose**: Test system with actual external APIs (limited)

**Test Scenarios**:
1. ⏳ Process 1 real video end-to-end (with test email)
2. ⏳ Verify all files generated correctly
3. ⏳ Verify email delivery
4. ⏳ Validate output quality

**Prerequisites**:
- Valid API keys in .env
- Test video URL
- Test email address

**Execution**: Manual trigger only (not in CI/CD)

---

### Performance Test (`test_performance.py`)

**Purpose**: Validate performance requirements

**Test Cases**:
- ⏳ `test_single_video_processing_time` - ≤15 minutes
- ⏳ `test_audio_download_time` - ≤5 minutes for 1-hour video
- ⏳ `test_transcription_time` - ≤3 minutes
- ⏳ `test_content_generation_time` - ≤3 minutes
- ⏳ `test_pdf_rendering_time` - ≤30 seconds
- ⏳ `test_email_delivery_time` - ≤10 seconds

**Approach**: Use real or mocked data, measure timing

---

### Cost Validation (`test_cost_validation.py`)

**Purpose**: Validate cost requirements

**Test Cases**:
- ⏳ `test_transcription_cost_per_video` - ≤$0.36
- ⏳ `test_generation_cost_per_video` - ≤$0.12
- ⏳ `test_total_cost_per_video` - ≤$0.50
- ⏳ `test_batch_cost_100_videos` - ≤$50

**Approach**: Calculate based on API pricing

---

## Acceptance Tests

### Functional Requirements Validation

**FR-001: Video Discovery**
- ⏳ System discovers 100+ videos per search
- ⏳ Metadata extraction is complete
- ⏳ Duration filtering works correctly

**FR-002: Email Extraction**
- ⏳ Emails extracted from 30%+ of descriptions
- ⏳ Email validation works (zero false positives)
- ⏳ Confidence scoring is accurate

**FR-003: Audio Download**
- ⏳ 95%+ success rate on audio downloads
- ⏳ Audio format is correct (MP3, 16kHz, mono)
- ⏳ Download completes in ≤5 minutes

**FR-004: AI Transcription**
- ⏳ Transcription accuracy ≥90%
- ⏳ Completes in ≤3 minutes for 1-hour audio
- ⏳ Cost is ≤$0.36 per video

**FR-005: Ebook Generation**
- ⏳ Ebook is 2500+ words (10+ pages)
- ⏳ Professional quality achieved
- ⏳ Cost is ≤$0.09 per ebook

**FR-006: Guide Generation**
- ⏳ Guide has exactly 10 insights
- ⏳ Each insight is 2-3 sentences
- ⏳ Cost is ≤$0.03 per guide

**FR-007: PDF Rendering**
- ⏳ PDFs render correctly
- ⏳ File size <2MB per PDF
- ⏳ Completes in ≤30 seconds

**FR-008: Email Delivery**
- ⏳ 95%+ delivery rate
- ⏳ Both PDFs attached correctly
- ⏳ Personalization works

**FR-009: Progress Tracking**
- ⏳ All steps logged with timestamps
- ⏳ CSV format correct
- ⏳ Survives crashes

**FR-010: Error Handling**
- ⏳ All errors classified correctly
- ⏳ Retry logic works
- ⏳ Max 3 attempts per step

**FR-011: Batch Processing**
- ⏳ Processes 100 videos successfully
- ⏳ Success rate ≥85%
- ⏳ Completes in ≤24 hours

---

### Non-Functional Requirements Validation

**NFR-001: Performance**
- ⏳ Single video: ≤15 minutes
- ⏳ 100 videos: ≤24 hours
- ⏳ All timing requirements met

**NFR-002: Reliability**
- ⏳ 85%+ end-to-end success rate
- ⏳ 95%+ email delivery rate
- ⏳ Graceful degradation works

**NFR-003: Cost Efficiency**
- ⏳ ≤$0.50 per video
- ⏳ ≤$50 for 100 videos
- ⏳ Meets cost targets

**NFR-004: Security**
- ⏳ No hardcoded API keys
- ⏳ .env in .gitignore
- ⏳ Input validation works
- ⏳ No security vulnerabilities

**NFR-005: Maintainability**
- ⏳ Code is modular
- ⏳ Type hints throughout
- ⏳ Documentation complete
- ⏳ 80%+ code coverage

**NFR-006: Usability**
- ⏳ Clear progress output
- ⏳ Meaningful error messages
- ⏳ Simple configuration
- ⏳ Readable outputs

---

## Test Execution

### Running Tests

```bash
# Run all unit tests
pytest tests/unit/ -v

# Run specific test file
pytest tests/unit/test_models.py -v

# Run with coverage
pytest tests/unit/ --cov=src --cov-report=html

# Run integration tests
pytest tests/integration/ -v

# Run all tests
pytest tests/ -v
```

### Test Environment

**Setup**:
```bash
# Install test dependencies
pip install pytest pytest-cov pytest-mock

# Set test environment variables
export ENV=test
export CLAUDE_API_KEY=test-key
export SENDGRID_API_KEY=test-key
```

**Test Data**:
- Located in `tests/fixtures/`
- Sample video metadata
- Sample transcripts
- Sample email templates
- Mock API responses

---

## Test Metrics

### Coverage Requirements

**Overall Target**: 80% code coverage

**Module Targets**:
- Models: 95%
- Email extraction: 85%
- Audio download: 80%
- Transcription: 85%
- Content generation: 85%
- PDF rendering: 80%
- Email delivery: 85%
- Error handling: 90%

### Success Criteria

**Unit Tests**: All pass (0 failures)
**Integration Tests**: All pass (0 failures)
**System Tests**: 85%+ success rate on test batch
**Acceptance Tests**: All functional/non-functional requirements validated

---

## Test Schedule

### Phase 1: Unit Tests (2 days)
- Day 1: Models, email extraction, audio download
- Day 2: Transcription, content generation, PDF, email

### Phase 2: Integration Tests (1 day)
- Day 3: Pipeline, batch processing, configuration

### Phase 3: System Tests (1 day)
- Day 4: E2E, performance, cost validation

### Phase 4: Acceptance (1 day)
- Day 5: Validate all requirements, final report

---

## Test Reporting

### Test Report Contents

1. **Summary**: Pass/fail counts, coverage percentage
2. **Detailed Results**: Per-test results with timing
3. **Coverage Report**: HTML coverage report
4. **Failed Tests**: Details of any failures
5. **Performance Metrics**: Timing for key operations
6. **Recommendations**: Areas for improvement

### Report Generation

```bash
# Generate HTML coverage report
pytest tests/ --cov=src --cov-report=html

# View report
open htmlcov/index.html
```

---

## Risk Mitigation Testing

### High-Risk Areas

1. **API Integrations** (external dependencies)
   - Mock all external APIs in unit tests
   - Limited real API tests in system tests
   - Test error handling thoroughly

2. **File Operations** (temp files, cleanup)
   - Use pytest tmp_path fixture
   - Test cleanup in all scenarios
   - Verify no file leaks

3. **Cost Overruns** (API costs)
   - Validate cost calculations
   - Use mocks for expensive operations
   - Track usage in test runs

4. **Data Quality** (transcription, generation)
   - Manual quality checks on samples
   - Automated length/format validation
   - Test edge cases (poor audio, short content)

---

## Continuous Integration

### CI/CD Pipeline

```yaml
# GitHub Actions example
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.10
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-cov pytest-mock
      - name: Run tests
        run: pytest tests/ --cov=src --cov-report=xml
      - name: Upload coverage
        uses: codecov/codecov-action@v2
```

---

## Next Steps

1. ✅ Create test fixtures (sample_data.py)
2. ✅ Write unit tests for models
3. ⏳ Write remaining unit tests (email, audio, etc.)
4. ⏳ Write integration tests
5. ⏳ Write system tests
6. ⏳ Run full test suite
7. ⏳ Generate coverage report
8. ⏳ Fix any failures
9. ⏳ Achieve 80%+ coverage
10. ⏳ Execute acceptance tests

---

## Test Status Summary

**Unit Tests**: 28/50 written (56%)
**Integration Tests**: 0/15 written (0%)
**System Tests**: 0/10 written (0%)
**Acceptance Tests**: 0/11 validated (0%)

**Overall Progress**: 28/86 tests complete (33%)

**Next Priority**: Complete remaining unit tests
