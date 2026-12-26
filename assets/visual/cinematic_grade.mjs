// Preserve the original ACES film response: a real dark toe, natural colour,
// and a compressed highlight shoulder. Fixed per-location gains are modest;
// no global desaturation, automatic adaptation, extra framebuffer or pass.
import * as T from './vendor/three.mjs';

const EXPOSURE = Object.freeze({
 office:1.04, inquiry:1.04, reading_hall:1.03, contest_hall:1.01,
 e07_garage:1.03, e07_training:1.03, rain_cabin:1.06,
 night_duty:1.03, rain_street:1.02, blackout_court:1.03,
});
export const cinematicExposure=mood=>Object.hasOwn(EXPOSURE,mood)?EXPOSURE[mood]:1.02;
export function configureFilmRenderer(renderer){
 renderer.outputColorSpace=T.SRGBColorSpace;
 renderer.toneMapping=T.ACESFilmicToneMapping;
 renderer.toneMappingExposure=cinematicExposure('office');
}
export function applyFilmExposure(renderer,mood){renderer.toneMappingExposure=cinematicExposure(mood);}
