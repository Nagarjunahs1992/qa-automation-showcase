# Final reviewed suite

| ID | Title | Pre-condition | Steps | Expected result | Type |
|---|---|---|---|---|---|
| GL-01 | Default is no limit | Open network exists | Open network details | Shows "No limit" | Functional |
| GL-02 | Admin sets 60-minute limit | Admin logged in | 1. Edit open network 2. Set 60 3. Save | Saved; list shows "Limit: 60 min" | Functional |
| GL-03 | Minimum 15 accepted | Admin logged in | Set 15, save | Saved | Boundary |
| GL-04 | 14 rejected | Admin logged in | Set 14, save | Error: "15–1440 minutes" | Boundary |
| GL-05 | Maximum 1440 accepted | Admin logged in | Set 1440, save | Saved | Boundary |
| GL-06 | 1441 rejected | Admin logged in | Set 1441, save | Error: "15–1440 minutes" | Boundary |
| GL-07 | Non-multiple of 15 rejected | Admin logged in | Set 20, save | Error: "steps of 15" | Negative |
| GL-08 | WPA2 network rejects limit | Admin logged in | Set limit on WPA2 network | Setting not allowed | Negative |
| GL-09 | Guest disconnected at limit | Limit 15 on open network | Connect guest; wait 15 min | Disconnected; splash page shown again | Functional |
| GL-10 | Active session keeps old limit | Guest connected, limit 60 | Change limit to 15 | Active guest disconnected at 60, new guests at 15 | State |
| GL-11 | Viewer sees but cannot change | Viewer logged in | Open network; try to save via UI and API | Value visible; UI blocked; API 403 | RBAC |
| GL-12 | UI matches API | Limit set to 45 | Compare list and GET /networks/{id} | Both show 45 | Consistency |
| GL-13 | Turn limit off | Limit 60 set | Set to off, save | Shows "No limit" | Functional |
