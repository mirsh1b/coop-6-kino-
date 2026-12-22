// Final bone world transforms are established by perform(). Refresh only the
// palette buffer: no scene/world update and no extra render. A High renderer
// can skip a culled skin on one view and then, on the very next cut/seek,
// submit its stale palette before Three has refreshed that texture.
export function syncSubmittedPose(actor){
 if(!actor.group.visible)return 0;
 for(const palette of actor.palettes)palette.update();
 return actor.palettes.length;
}
