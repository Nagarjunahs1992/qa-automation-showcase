# AI draft (unedited)

| ID | Title | Pre-condition | Steps | Expected result | Type |
|---|---|---|---|---|---|
| TC01 | Set 60-minute limit on open network | Admin logged in | 1. Edit Guest network 2. Set limit 60 3. Save | Saved; list shows "Limit: 60 min" | Functional |
| TC02 | Minimum value 15 accepted | Admin logged in | Set 15, save | Saved | Boundary |
| TC03 | Maximum value 1440 accepted | Admin logged in | Set 1440, save | Saved | Boundary |
| TC04 | Value 10 rejected | Admin logged in | Set 10, save | Error shown | Boundary |
| TC05 | Value 2000 rejected | Admin logged in | Set 2000, save | Error shown | Boundary |
| TC06 | Guest disconnected after limit | Limit 15 set | Connect guest, wait 15 min | Guest disconnected | Functional |
| TC07 | Viewer cannot edit limit | Viewer logged in | Open Guest network | Limit field disabled | RBAC |
| TC08 | Limit on WPA2 network | Admin logged in | Edit Corp network, set 60 | Saved | Functional |
| TC09 | Error message text is red | Admin logged in | Enter 10 | Error text is red | UI |
| TC10 | Set 60-minute limit and save | Admin logged in | Set 60, save | Saved | Functional |
