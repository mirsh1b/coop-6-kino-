// A single film-response transform in the existing WebGL forward render.
// AgX softens saturated highlights and opens the deep toe without a compositor
// or another framebuffer/pass. One scene-level exposure shared by the seats;
// no camera-centred adaptation, time-based pumping or quality downgrade.
import * as T from './vendor/three.mjs';

const EXPOSURE = Object.freeze({
 office:1.55, inquiry:1.48, reading_hall:1.46, contest_hall:1.50,
 e07_garage:1.54, e07_training:1.53, rain_cabin:1.18,
 night_duty:1.10, rain_street:1.12, blackout_court:1.08,
});
export const cinematicExposure = mood => Object.hasOwn(EXPOSURE,mood)?EXPOSURE[mood]:1.48;
export function configureFilmRenderer(renderer){
 renderer.outputColorSpace=T.SRGBColorSpace;
 renderer.toneMapping=T.AgXToneMapping;
 renderer.toneMappingExposure=cinematicExposure('office');
}
export function applyFilmExposure(renderer,mood){
 renderer.toneMappingExposure=cinematicExposure(mood);
}
