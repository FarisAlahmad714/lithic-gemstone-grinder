import { readFile } from "node:fs/promises";
import path from "node:path";
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

if (!("ProgressEvent" in globalThis)) {
  globalThis.ProgressEvent = class ProgressEvent {
    constructor(type, init = {}) {
      this.type = type;
      Object.assign(this, init);
    }
  };
}

const loader = new GLTFLoader();
const files = [
  "c-geode.glb",
  "d-meteorite.glb",
  "e-monolith.glb",
  "mechanism-lid.glb",
  "mechanism-lower.glb",
];

for (const filename of files) {
  const bytes = await readFile(path.join("public", "models", filename));
  const buffer = bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength);
  const gltf = await new Promise((resolve, reject) => loader.parse(buffer, "", resolve, reject));
  gltf.scene.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(gltf.scene);
  const size = box.getSize(new THREE.Vector3());
  const center = box.getCenter(new THREE.Vector3());
  let meshes = 0;
  gltf.scene.traverse((node) => { if (node instanceof THREE.Mesh) meshes += 1; });
  console.log(JSON.stringify({ filename, meshes, min: box.min.toArray(), max: box.max.toArray(), size: size.toArray(), center: center.toArray() }));
}
