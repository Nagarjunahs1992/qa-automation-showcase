# Review notes

| AI case | Decision | Why |
|---|---|---|
| TC04 / TC05 | **Fixed** | Wrong boundaries. Test 14 and 1441 (just outside), not arbitrary values. Also need "not a multiple of 15" (e.g. 20). |
| TC06 | **Fixed** | Must also check the splash page appears again (req 3), not only the disconnect. |
| TC07 | **Fixed** | Req 4 says viewers *can see* the setting — check the value is visible, and that the API rejects a change (403), not just a disabled field. |
| TC08 | **Removed → replaced** | Req 1 limits this to OPEN networks. The expected result was wrong; the correct test is that WPA2 networks reject the setting. |
| TC09 | **Removed** | Tests styling, not the rule. Low value. |
| TC10 | **Removed** | Duplicate of TC01. |
| — | **Added** | Default is "off / No limit" (req 2). |
| — | **Added** | Active session keeps its original limit after a change (req 5) — the AI missed this completely. |
| — | **Added** | UI value matches API value (consistency). |
| — | **Added** | Turning the limit off again restores "No limit". |

**Open question for product:** what happens to the limit if an OPEN network is later changed to WPA2?
