# Anno Pose Fix 0.1.0

Client experiment for Minecraft Java 1.21.1 and NeoForge 21.1.268. The mixin adjusts idle arm angles for a main-hand crossbow, musket or matchlock with an empty off hand. Native use and custom poses take priority. Vanilla first-person item rendering is unchanged.

## Build
Use Java 21 in a NeoForge 21.1.268 MDK. Copy src/main into an empty mod source set, remove the MDK example and generated mod descriptor, and run gradlew build. The local prototype used javac against the installed NeoForge and mapped game classpath with annotation processing disabled. Include both resources at their original relative paths in the JAR.

## Test in a duplicate client
1. Keep Age of Sail 2.3.0, Better Combat 2.4.0 and Player Animator 2.0.4. Add the JAR to mods on the client only.
2. Compare third-person front and side views with an unloaded musket, a loaded musket and a crossbow. Check both dominant hands and crouching.
3. Aim, reload, swing, switch weapons and equip a shield. Record any snapping or hand separation. Repeat with First-person Model in a separate copy.
4. Check a second player sees the same movement with the patch on both clients. Remove the JAR to roll back.

Do not transfer worlds or experimental JARs to the campaign during testing.


## First-person compatibility test

- [First-person Model 2.8.0](https://modrinth.com/project/H5XMjpHi/version/UnFqHSAN)
- [Not Enough Animations 1.12.8](https://modrinth.com/project/MPCX6s5C/version/wu7rqD9A)
- [First Person Model Compat 1.2.1](https://modrinth.com/mod/fpm-x-compat/version/QJKhUegk)

In the isolated Anno client, the compatibility bridge initialized with Better Combat 2.4.0 and detected Curios. The unloaded musket disappeared from view during the opening reload stages with the default first-person settings. The same musket completed reloading and showed a loaded state, so the problem was visual.

In `config/firstperson.json`, append `"blackpowder:musket"` to `autoVanillaHands`, keeping the existing entries. With the equivalent setting applied in game, the musket was visible at both sampled reload stages and reached the loaded state. First-person Model stayed enabled. The crossbow's idle pose was visible. This is a client-side setting and works with Anno Pose Fix 0.1.0.

Full reload animation playback, aiming, the matchlock, active Better Combat swings and dedicated multiplayer still need separate verification.
