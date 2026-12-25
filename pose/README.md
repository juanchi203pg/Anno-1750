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
