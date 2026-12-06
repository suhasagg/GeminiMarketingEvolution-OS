# Google integration runbook

Install optional dependencies in separate environments as needed:

    pip install -e '.[google]'
    pip install -e '.[adk,mcp]'
    pip install -e '.[mmm]'

## Gemini
Configure GOOGLE_API_KEY or authorized Vertex AI ADC/project/location according to Google GenAI SDK documentation, plus GME_GEMINI_MODEL and optionally GME_EMBED_MODEL. The CLI's --gemini or --semantic flags explicitly allow model calls; only synthetic metrics/evidence are sent. Select available model identifiers for your project. Never commit credentials.

    gme --db demo.db experiment --n 60 --gemini
    gme research --generations 3 --gemini
    gme --db demo.db evidence study:STUDY_ID 'allocation outcomes' --semantic

## Ads
Create a Google Ads test account with developer token and read-authorized user configuration. Set GME_ADS_CONFIG (local Google Ads YAML file) and GME_ADS_CUSTOMER (digits only). Code verifies customer.test_account before querying campaign metadata.

    gme google-read ads-test --confirm-authorized-read

Test campaigns do not serve live traffic. No writes or billing changes are available. Follow https://developers.google.com/google-ads/api/docs/best-practices/test-accounts.

## GA4 and BigQuery
Set GME_GA4_PROPERTY and configure ADC with appropriate read-only Analytics scope/property permissions. Set GME_BQ_TABLE to a dedicated project.dataset.table containing aggregate channel, spend and revenue, with read-only dataset access and query job permissions. Query charges may apply.

    gme google-read ga4 --confirm-authorized-read
    gme google-read bigquery --confirm-authorized-read

Do not export report output or logs containing confidential business information.

## ADK and MCP
Call gme.adk_agent.create_agent() inside your authorized ADK runtime. The tool only reads the local synthetic plan. A live ADK runner/session demonstration is not included. Launch python -m gme.mcp_server for read-only stdio tools, with GME_DB set to the authorized registry. Native A2A transport is not implemented.

## Meridian
Construct InputData using the official data builder or loader and call gme.mmm.fit(input_data, model_spec). This invokes actual SDK sampling but is not a complete data pipeline. Sampling is compute-intensive. Review diagnostics and uncertainty independently. Reference: https://developers.google.com/meridian/notebook/meridian-getting-started and https://developers.google.com/meridian/docs/user-guide/run-model.

No live Google SDK calls, production Ads account reads, or fitted Meridian model were verified in this release.
