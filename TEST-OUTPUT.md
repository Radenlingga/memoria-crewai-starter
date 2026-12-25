# Cross-run test output

Tested 2026-12-23 with a real Memoria account. Two separate calls,
the second with no knowledge of the first except the API key.

Save:

    memory_id: mem-7701a1078660c8687883e76346fccb06
    verification: verified
    signed_by: radenlingga/main
    receipt status: waiting_for_batch (anchors in the next hourly batch)

Recall in a fresh process, query "launch code word":

    note: CrewAI Memoria starter cross-run test: the launch code word is kestrel.
    verification: verified

PASS: a fresh process recalled the saved fact.
