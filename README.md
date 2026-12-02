A simple script I wrote that gets all of the current listings on AFBostäder, filters them based on my requirements then sends a notification to my phone with the amount of listings fullfilling those requirements.

Uses the Ntfy API to deliver the mobile notification, to use this project you'll have to set up a Ntfy messaging board and insert your token inside of the main.py file

Personally I automated the script by running it as a systemd systemd timer on a Raspberry Pi so I get a notification automatically every day
