# How I rescued my bricked Rabbit R1

My R1 was stuck in a loop. Every 13 seconds or so it showed this, shut off, and started over:

```
dm-verity corruption
Your device is corrupt.
It can't be trusted and may not work properly.
Press power button to continue.
Or, device will power off in 5s
```

I asked Rabbit for help. They declined and told me it was unfixable.

It's running rabbitOS again. If yours shows that same message, here is what I did.

## Before you start

- This erases everything on your R1, for good.
- It worked on one R1, mine. I can't promise it will work on yours, and flashing can make things worse. You do this at your own risk.
- Your bootloader has to be unlocked already. Mine was. Step 4 shows you how to check without changing anything.

You need a Mac, a USB cable that carries data, and about an hour.

## Use a Mac if you can

I did the whole repair from a Mac. I started on a Windows 11 Pro PC and never got as far as talking to the R1. The Mac saw it right away, with no driver to install.

If you only have Windows, read [what went wrong for me](#windows-wont-talk-to-the-r1) first. `r1_fastboot.py` only works on a Mac. I haven't tried Linux.

## Step 1: Get the files

1. On this page, click **Code**, then **Download ZIP**. Unzip it.
2. Download [rabbit_OS_v0.8.293.zip](https://github.com/rabbit-hmi-oss/firmware/releases/tag/v0.8.293) from Rabbit. It's about 1 GB. Unzip that too.
3. Install Google's [Android platform-tools](https://developer.android.com/tools/releases/platform-tools). If you use Homebrew:

```bash
brew install --cask android-platform-tools
```

## Step 2: Open Terminal in the right folder

Type `cd`, then a space. Drag the unzipped folder from this page into the Terminal window and press Return.

Keep this window open. Every command below goes here.

## Step 3: Put the R1 in fastboot mode

1. Unplug any other Android devices.
2. Plug the R1 into your Mac and let it loop.
3. Run this:

```bash
python3 r1_fastboot.py
```

You should see `fastboot device found` in Terminal and `=> FASTBOOT mode...` on the R1. If not, run it again. The R1 only shows up for about 2 seconds per loop, so it can take a few tries.

## Step 4: Check that your R1 matches mine

Run these one at a time:

```bash
fastboot getvar product
```

```bash
fastboot getvar unlocked
```

```bash
fastboot getvar current-slot
```

You want to see `k65v1_64_bsp`, then `yes`, then `a`.

**Stop here if any answer is different.** If `unlocked` says `no`, these steps won't work on your R1 as written.

## Step 5: Reinstall rabbitOS

This is the step that erases your R1.

1. Find your serial number. It's the first thing on the line this prints:

```bash
fastboot devices
```

2. Type `bash flash_r1_slot_a.sh`, a space, your serial number, and another space.
3. Open the unzipped Rabbit download and find the folder with `super.img` in it. Drag that folder into Terminal. The line should look like this:

```
bash flash_r1_slot_a.sh YOUR_SERIAL /path/to/the/rabbit/folder
```

4. Press Return. Mine took about a minute and a half. Don't touch the cable or let the Mac sleep.

You're done when it says `ALL PARTS FLASHED`. You'll see some `Fetching super ... FAILED` lines along the way. Ignore those, as long as the `Sending` and `Writing` lines say `OKAY`.

Don't restart the R1 yet. When I did, it went right back to looping. The next step is what fixed it.

## Step 6: Clear the "corrupt" flag

Run these one at a time:

```bash
python3 make_marker.py
```

```bash
fastboot flash para para_ota_marker.simg
```

```bash
fastboot reboot
```

## Step 7: Let it start

- If you get a menu that says `fastbootd`, good. You're past the warning. Run `fastboot reboot` one more time.
- If you see the rabbit logo or an animation, leave it alone for up to 10 minutes.
- If you see the welcome screen, you did it.

## Step 8: Link it to your account

The R1 will ask for a QR code. Sign in at [rabbit.tech/activate](https://www.rabbit.tech/activate) and scan the code there.

I didn't get a code at first, because my account still thought the R1 was linked. To fix that:

1. Go to [os3.rabbit.tech](https://os3.rabbit.tech/) and open **settings**, then **r1**.
2. Click **unlink r1**.
3. Go back to [rabbit.tech/activate](https://www.rabbit.tech/activate).

## Troubleshooting

These are the problems I ran into, in the order you might hit them, and what I did about each one.

### Windows won't talk to the R1

My PC runs Windows 11 Pro with the latest updates as of December 2026. This is what I ran into:

1. Windows could see the R1 (it shows up as `MT65xx Preloader`) but had no driver for it, so there was no port to send commands to.
2. Rabbit's driver download has "signed" in its name, but Windows reported the installer inside as not signed. I didn't run it.
3. Microsoft's catalog has a MediaTek driver that is properly signed and matches the R1. It's from 2015, though, and Windows' Memory Integrity setting would probably have blocked it. I didn't install it, so I can't say for sure.
4. Getting past that could have meant turning off Windows security features. I wasn't going to do that for this.

What I did: unplugged the R1 from the PC and plugged it into a Mac. That was the end of the driver problem.

If Windows is all you have, borrowing a Mac for an hour is the route I'd take. Please don't turn off your PC's security just to load a driver.

### The script can't catch the R1

You'll see `no fastboot device`. The R1 is only visible for about 2 seconds per loop.

1. Check that the R1 is still looping.
2. Try another cable. Some only charge.
3. Plug straight into the Mac, not through a hub.
4. Run `python3 r1_fastboot.py` again.

### You see "Fetching super ... FAILED" in step 5

I got this on almost every part. Newer versions of `fastboot` ask the R1 for something it doesn't support, then carry on. If the `Sending` and `Writing` lines say `OKAY`, you're fine.

If one of those fails, the script stops. Leave the R1 plugged in, check the cable, and run the same command again.

### It still loops after reinstalling rabbitOS

This is where I got stuck. The install had no errors and the R1 looped anyway. I went down two wrong paths:

- I suspected the battery, because the R1's log showed it turning fully off with no crash. It was shutting itself off on purpose when the 5 seconds ran out.
- I suspected a bad download. The files checked out fine.

What got me unstuck was reading the screen during the loop. If yours says "dm-verity corruption", go to step 6.

To check your own download, run this on the zip from Rabbit:

```bash
shasum -a 256 ~/Downloads/rabbit_OS_v0.8.293.zip
```

Mine was `f6c28b221a91055ec5e44ab0ac0ee59c7e6b52fac12ad08f2bb23c8f0551c6c0`. Rabbit doesn't publish one to compare with, so this only tells you whether we have the same file.

### The side button won't get it out of fastboot mode

Holding it did nothing for me. Plug the R1 into the Mac and run:

```bash
fastboot reboot
```

### Pressing the button at the warning does nothing

The warning says to press the power button to continue. I tried, and the screen just went black. Skip it and do step 6.

### It stops at a "fastbootd" menu after step 6

This worried me, but it was good news. It can't reach that menu while the warning is blocking it. Run `fastboot reboot` once more.

### The Mac stops seeing the R1 after step 7

That's normal. Mine disappeared from USB once rabbitOS was starting. Look at the R1's screen instead.

### There's no QR code in step 8

Your account probably still has the R1 linked. Unlink it first, as shown in step 8.

### The warning comes back after step 6

The R1 is probably failing the check again. If it had custom or modified software, make sure you did step 5. If you already did, the storage may be wearing out.

### Your bootloader is locked

Mine wasn't, so I can't give you tested steps. You may be able to write the marker with a tool called `mtkclient`. If you try it, write only the 4 bytes at offset `0x1000` of `para`, and don't overwrite the start of that partition.

### Should you use Rabbit's web flash tool instead?

I stayed away from its "Flash Stock ROM" button. It also rewrites the first startup stage and locks the bootloader again. At least one person ran it, ended up locked, and [still had the warning](https://github.com/RabbitHoleEscapeR1/r1_escape/issues/96).

Whatever you do, don't lock the bootloader until rabbitOS starts cleanly.

## Why this works

You can skip this part if you just want your R1 back.

When the R1 decides its software is corrupt, the bootloader saves a flag in a partition called `seccfg`. From then on you get the warning and the shutdown, even if the software is fine. Reinstalling over a cable doesn't touch that flag.

I took apart the bootloader from v0.8.293 (`lk.img`). The only code I found that clears the flag runs on the first start after a normal over-the-air update. It looks for 4 non-zero bytes at offset `0x1000` of `misc`, which on the R1 is the `para` partition. `make_marker.py` builds a tiny image that sets those bytes and skips the rest of `para`. The bootloader sees it, clears the flag, and resets the marker.

I don't know if step 6 works without step 5. I did both. I also only looked at the v0.8.293 bootloader.

Someone else [fixed theirs by resetting the same flag](https://github.com/RabbitHoleEscapeR1/r1_escape/issues/97) with `mtkclient`, so there is more than one way in.

## Tell me how it went

Open an issue and say whether it worked and which step you got to. Leave out your serial number and IMEI.

I'm not affiliated with Rabbit. I worked this out with a lot of help from Claude Code.
