# The phone journey, from opening to chat

Every state a reader on an upright phone can be in, and what moves them on. The layout rule is one idea: **up and down moves through time, sideways moves through stories and pages, and what you press sits under your thumb.** The design rules behind it are in `frontend/DESIGN.md`.

Each table says how the step was checked on 2026-12-23:

- **iPhone**: walked in Safari on the iPhone 18 Pro (6.3") or Pro Max (6.9") simulator.
- **Chromium**: walked by script in a phone-sized browser. Signed-in steps used a throwaway account on a local Firebase emulator.
- **Code**: read from the source and not walked.

## The whole app

Four things are true at once, whichever screen is showing.

```mermaid
stateDiagram-v2
    state "The app on a phone" as App {
        state "Where you are" as Place {
            [*] --> Journey
            Journey --> Stories: Enter
            Journey --> Library: dock
            Journey --> You: dock
            Library --> Stories: a door
            Library --> Story: a search result, Surprise me
            You --> Story: Continue reading
            You --> SignIn: Sign in
            Stories --> Story: Read this story
            Stories --> Journey: back
            Story --> Stories: back
            Story --> SignIn: owl, Sign in
            SignIn --> Story: signed in, same page, owl open
            SignIn --> You: signed in from You
        }
        --
        state "Account" as Account {
            [*] --> Checking
            Checking --> SignedOut
            Checking --> SignedIn
            SignedOut --> SignedIn: sign in or register
            SignedIn --> SignedOut: sign out or delete account
        }
        --
        state "Theme" as Theme {
            [*] --> FollowsPhone
            FollowsPhone --> Chosen: Light theme switch on You
        }
        --
        state "Motion" as Motion {
            [*] --> Moving
            Moving --> Still: the phone asks for reduced motion
        }
    }
```

The dock (Journey, Library, You) shows on every screen except inside a story and on the sign-in pages, which carry their own back button. A phone turned sideways gets the laptop's top bar and the map instead.

## Journey (home)

```mermaid
stateDiagram-v2
    [*] --> FallingYears: first visit
    [*] --> Painting: later visits, reduced motion
    FallingYears --> Painting: 3 seconds, or any touch
    Painting --> Painting: swipe up or down, rail
    Painting --> Touring: play
    Touring --> Painting: any touch, pause, last empire
    Painting --> Map: map button
    Map --> Painting: Paintings
    Map --> Map: play, pause, drag the timeline
    Painting --> Diving: Enter
    Map --> Diving: Fly to the capital
    Painting --> Story: Back to an unfinished story
    Diving --> Stories
```

| Step | Checked |
|---|---|
| Falling years settle on the Pandyas | iPhone |
| One flick moves one empire; a short drag springs back | iPhone |
| Tour, about 2 seconds an empire | Chromium |
| Map and back | Chromium |
| 3D stage missing (no WebGL, data saver): plain paintings, same controls | Code |

## Stories of one empire

```mermaid
stateDiagram-v2
    [*] --> Fetching
    Fetching --> Failed: no connection
    Failed --> Fetching: Try again
    Fetching --> NoneYet: empire has no stories
    Fetching --> Deck
    note right of Fetching: the capital builds itself meanwhile
    state Deck {
        [*] --> Capital: arriving
        [*] --> OneStory: back from an unfinished story
        Capital --> Capital: drag to turn it, tilt
        Capital --> OneStory: Choose a story, swipe below the city
        OneStory --> Capital: swipe back past the first
        OneStory --> OneStory: swipe sideways
        OneStory --> AllStories: cards button
        AllStories --> OneStory: choose one, pull down, close
        OneStory --> AboutEmpire: empire name
        AboutEmpire --> OneStory: pull down, close
    }
    Deck --> Story: Continue (from the capital), Read this story, Continue from page N, Read again
```

| Step | Checked |
|---|---|
| Capital builds, turns under the thumb, and leads to the stories | iPhone |
| The capital has no lamps on it and counts finished stories in words | Chromium |
| No WebGL, or data saver: the empire's painting instead of the city | Code |
| Swipe turns exactly one story | iPhone |
| List and about sheets open and close | Chromium |
| Failed, none yet | Code |

## A story

```mermaid
stateDiagram-v2
    [*] --> Opening
    Opening --> NotFound
    Opening --> Failed
    Failed --> Opening: Try again
    Opening --> Notice: first story on this phone
    Notice --> Title: Start reading
    Opening --> Title: unread
    Opening --> Reading: half read, or a link to a page
    Title --> Reading: Begin reading
    state Reading {
        [*] --> BarsShowing
        BarsShowing --> BarsAway: scroll down
        BarsAway --> BarsShowing: scroll up, tap, end of page, new page
        BarsShowing --> Settings: Aa
        Settings --> BarsShowing: close
        BarsShowing --> Listening: headphones
        Listening --> BarsShowing: stop
        BarsShowing --> Owl: Ask, or select words and ask
        Owl --> BarsShowing: pull down, close
    }
    Reading --> Reading: pull the leaf, or Next, Previous
    Reading --> DarkPainting: Finish, first time
    Reading --> Finished: Finish, read before or reduced motion
    DarkPainting --> Finished: carry the flame to the lamp, or Light it for me
    Finished --> NextStory: read the next one
    Finished --> Reading: last page, read it again
    Finished --> Stories: back to the capital
```

| Step | Checked |
|---|---|
| Notice, title, pull a leaf to turn one part | iPhone |
| Flame carried to the lamp, card won | iPhone |
| Reduced motion goes straight to the lit lamp | Chromium |
| Bars leave and return, settings, Finish | Chromium |
| Achievement notice waits until the story is put down | Chromium |
| Listen, select words and ask, not found, failed | Code |

## Asking the owl

```mermaid
stateDiagram-v2
    [*] --> Checking
    Checking --> NeedsAccount: signed out
    Checking --> NeedsConsent: consent missing, or under 18
    Checking --> NeedsEmail: email not confirmed
    Checking --> Ready
    NeedsAccount --> SignIn
    NeedsAccount --> Register
    NeedsConsent --> You: account section
    NeedsEmail --> Ready: link opened
    Ready --> Waiting: send, starter question, voice
    Waiting --> Streaming: first words
    Streaming --> Answered
    Waiting --> Failed: no answer after one quiet retry
    Failed --> Waiting: try again
    Answered --> Waiting: follow-up or new question
    Answered --> Ready: clear
    Waiting --> LimitReached: daily limit used
```

The question you asked goes to the top of the sheet, so a long answer is read from its first line. With the keyboard up, the sheet fits itself into the space above it.

| Step | Checked |
|---|---|
| Sheet sits above the keyboard | iPhone |
| Needs an account, starters, live answer, follow-ups, count left today | Chromium |
| Consent, voice, failure, daily limit | Code |

## Signing in and registering

```mermaid
stateDiagram-v2
    [*] --> SignIn
    SignIn --> SignIn: wrong email or password, says so
    SignIn --> Done: email or Google
    SignIn --> Age: Create an account
    Age --> NoAccountNeeded: under 18, remembered
    Age --> Details: 18 or over
    Details --> ConfirmEmail: terms ticked, password of 8 or more
    Details --> Done: Google
    ConfirmEmail --> Done: I've confirmed it
    ConfirmEmail --> ConfirmEmail: Send it again
    ConfirmEmail --> Done: Do this later and read
    Done --> [*]: back to the page that asked
```

| Step | Checked |
|---|---|
| Register, confirm, land back on the same page with the owl open | Chromium |
| Sign out, wrong password, sign in again, chat still there | Chromium |
| Google, under 18, send again, do this later | Code |

## You

Continue reading comes first, then the cards won in each empire, then counts, achievements, settings (light theme, larger text, still pages), the account (consent, sign out, delete) and the site's own pages, which replace the footer. Signed out and signed in were both walked in Chromium. Deleting an account was read from code.
