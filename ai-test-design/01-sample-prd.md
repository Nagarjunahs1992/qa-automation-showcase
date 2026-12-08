# PRD (fictional): Guest Wi-Fi session time limit

**Goal:** venue owners can limit how long a guest stays connected to the Guest network.

## Requirements
1. Admins can set a session limit on any network with security = OPEN.
2. Allowed values: 15 to 1440 minutes, in steps of 15. Default: off.
3. When the limit is reached the guest is disconnected and sees the splash page again.
4. Viewers can see the setting but cannot change it.
5. Changing the limit applies to new sessions only; active sessions keep their original limit.
6. The setting is shown in the networks list as "Limit: 60 min" (or "No limit").
