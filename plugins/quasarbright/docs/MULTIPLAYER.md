# MULTIPLAYER.md: peer-to-peer browser games that work on office wifi

How to connect players' browsers in a static-site game (GitHub Pages, no server of our own).
Read this before building or changing any multiplayer networking. It came from a game that
worked at home but not on an office wifi (2026-12), fixed in two steps. Reference code: the
`net.mjs` of card-table (`quasarbright/card-table`) and of `sketches/onuw`.

## The stack

- **Trystero over Nostr relays, never PeerJS.** PeerJS depends on one broker, `0.peerjs.com`,
  and office filters block it: nobody on that wifi could even find the room. Trystero
  introduces browsers through public Nostr relays, several at once, so one blocked or dead relay
  doesn't matter. After the introduction, messages go browser to browser over WebRTC data
  channels.
- Load it from jsDelivr with a pinned version:
  `import("https://cdn.jsdelivr.net/npm/trystero@0.26.0/+esm")`. Retry the import once after
  about 1.5 s, and show a plain "couldn't load, check your connection" screen if it still fails.
- **Pass an explicit relay list** (`joinRoom({ appId, relayConfig: { urls: RELAYS } }, roomId)`).
  Trystero's built-in list includes dead relays that fill the console with errors, and some
  relays refuse its messages. Every player must use the same list. Start from the six in
  card-table's `net.mjs`, each of which paired two browsers on its own in a real test.
- Trystero action names are short (keep them to a few letters, such as `ctl` and `msg`).
  Actions handle JSON and chunk large payloads for you.

## Shape of the code

- **One transport module with a `local` twin.** A `BroadcastChannel` version with the same
  interface (`?net=local`) lets tabs of one browser play each other. All the normal browser
  tests run on it, so they need no network.
- **Host and guests on top of a mesh.** Trystero connects everyone in a room to everyone. Keep
  the game host-authoritative anyway: a small control channel says who is the host (`who` asks,
  `host` answers, then `join` and `bye`), and game messages go host to guest only. A new host
  broadcasts `who` and listens briefly (about 1.5 s) before claiming the room. If someone already
  hosts it, the earlier claim wins.
- **One Trystero room per room code per tab, kept for the life of the tab's use of it.** A
  guest retrying, or a guest taking over as host, reuses the room it already joined. Leaving and
  joining again with the same peer id confuses the other browsers, and the rejoined peer is never
  introduced again. Leave the room only after it has gone unused for a while (about 20 s).
- **Be patient when joining, and keep listening after showing an error.** Some networks take far
  longer than home wifi to connect (the browsers try every route through the firewall, and an
  early attempt can fail with "ICE failed" before a later one works). Card-table got through an
  office wifi where an identical setup that gave up after 12 s didn't. Wait at least 25 to 30 s
  for the host before showing "Room not found", then keep trying quietly behind that screen and
  drop into the room if the host turns up. Don't let a heartbeat kill a join attempt that is
  still connecting.
- Test the real transport too: an opt-in test (behind an environment variable, since it needs
  the internet) that opens players in separate browser processes, so a `BroadcastChannel` can't
  hide a bug. Have it cover joining, a refresh and rejoin, the host disappearing, and a code
  nobody hosts.

## If a network still can't connect: TURN

If the relays introduce the players (they see each other) but the direct connection never
opens, the network blocks peer-to-peer traffic outright, and the fix is a TURN server. A TURN
server passes the traffic along, ideally over TCP or TLS on port 443, which offices almost never
block. Trystero takes it as `turnConfig: [{ urls, username, credential }]` in the `joinRoom`
config. Free TURN needs Mike to sign up (Metered's free tier or Cloudflare's TURN service), so
ask him rather than reaching for an unknown public server. Patience fixed the office case
without TURN, so add TURN only once a network is shown to need it.
