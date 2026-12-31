// Render con luz suave: entorno, sombra, oclusion ambiental, brillo y antialias.
import * as T from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
export function crearRender(W, H, calidad = 1) {
  const r = new T.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); r.setSize(W, H, false); r.setPixelRatio(calidad);
  r.shadowMap.enabled = true; r.shadowMap.type = T.PCFSoftShadowMap; r.toneMapping = T.NeutralToneMapping; r.toneMappingExposure = 1.0;
  const env = new T.PMREMGenerator(r).fromScene(new RoomEnvironment(), .04).texture;
  const cam = new T.PerspectiveCamera(30, W / H, .3, 220), rt = new T.WebGLRenderTarget(W * calidad, H * calidad, { type: T.HalfFloatType, samples: 4 });
  const comp = new EffectComposer(r, rt), rp = new RenderPass(new T.Scene(), cam), ao = new GTAOPass(new T.Scene(), cam, W, H);
  ao.updateGtaoMaterial({ radius: .5, distanceExponent: 1.4, thickness: 1.2, scale: 1.25, samples: 12 }); ao.blendIntensity = .65;
  const bl = new UnrealBloomPass(new T.Vector2(W / 2, H / 2), .16, .55, .92); comp.addPass(rp); comp.addPass(ao); comp.addPass(bl); comp.addPass(new OutputPass());
  return { r, cam, env, ao, bl, pintar(esc) { rp.scene = esc; ao.scene = esc; esc.environment = env; esc.environmentIntensity = esc.userData.ambiente ?? .5; comp.render(); }, tam(w, h) { r.setSize(w, h, false); comp.setSize(w, h); cam.aspect = w / h; cam.updateProjectionMatrix(); } };
}
