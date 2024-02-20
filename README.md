# Introduction

welcome to by fast and hard verison of this intro.
rcli is , and will always be.

# Setup

it is necessary to connect rcli here are the instructions by AI

```
The error message suggests that the distant API (DAPI) is not enabled in your
REAPER instance to allow external communication with REAPER from Python scripts
using the `reapy-boost` module.

To fix this issue, you need to enable the distant API in REAPER by calling
`reapy_boost.config.enable_dist_api()` from within REAPER itself before running
the script. Here is how you can enable the distant API in REAPER:

1. Start REAPER.
2. Open the ReaScript console by going to `Extensions` > `ReaScript` > `ReaScript
   Console`.
3. In the ReaScript console, run the following command to enable the distant API:
   ```
   reapy_boost.config.enable_dist_api()
   ```
4. You should see a message confirming that the distant API has been enabled.

After enabling the distant API in REAPER, you should be able to run your Python
script using `reapy-boost` without encountering the warning message about the
distant API not being enabled.

```
