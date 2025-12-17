# Golf Hole Challenge plugin for CTFd

## Overview

This plugin provides a "Golf Hole Challenge" type (internally `golfholechallenge`). Instead of flags, each challenge is configured with a single integer `par`. Players submit a stroke count (integer) for the hole; the recorded score is the difference between strokes and par (score = strokes - par). Negative scores indicate under-par.

This is useful for gamified scoring where performance is measured against a target rather than a single secret flag.

## Features

- Admins specify a `par` value when creating a challenge.
- Players submit an integer stroke count; the backend computes and records score = strokes - par.
- Frontend overrides the default challenge UI to show the hole `par`, accept stroke input, and display the computed score.

## Installation

1. Clone this repository or download the source code.

```git clone https://github.com/tyc4d/CTFd-Sub-Question/ CTFd-Golf```

2. Place the `CTFd-Golf` directory into the `CTFd/plugins/` directory of your CTFd instance.
3. Restart the CTFd application.

## Usage

Admin workflow (create a golf hole):

1. Navigate to the CTFd Admin Panel → Challenges → Create.
2. Select the challenge Type `Golf Hole Challenge` (or `golfholechallenge`).
3. Fill in Name, Category, Description, and set a `Par` (integer). Ensure the plugin's create form includes `type: 'golfholechallenge'` and `par: <int>` in the POST payload.
4. Save. The challenge will show up like any other challenge.

Player workflow (submit strokes):

1. Open the challenge modal for a golf hole. The UI shows the configured `par` and an input for strokes.
2. Enter an integer stroke count and submit.
3. The frontend posts `{ challenge_id, strokes: <int> }` to `/api/v1/challenges/attempt`. The server should compute `score = strokes - par` and award that score to the user/team.

## Developer notes

- Frontend assets are in `assets/`:
    - `assets/create.js` — admin create form; ensure it sends `type: 'golfholechallenge'` and a `par` integer.
    - `assets/view.js` — challenge view and submit override; update it to read `data.par` and post `{strokes}` instead of flags/questions.
    - `assets/update.js` — small helper scripts.
- Translations are under `assets/translations/<lang>/translations.json`.
- DB changes and migrations belong in `migrations/` (Alembic). Decide whether to store `par` in `challenges.value` or a new `golf_holes` table/column; keep `upgrade()`/`downgrade()` symmetric.

## Testing

- Install the plugin under `CTFd/plugins/` and restart your CTFd server to test UI changes.
- For DB schema changes, add Alembic migrations and run the host project's migration workflow to apply them.

## License

This project is licensed under the Apache License 2.0 - see the [LICENSE](LICENSE) file for details.

This plugin is a derivative work based on [CTFd](https://github.com/CTFd/CTFd), which is also licensed under the Apache License 2.0.
