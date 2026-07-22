"use client";

import { useEffect, useRef, useState } from "react";
import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

type ProductId = "C" | "D" | "E";
type ViewMode = "exterior" | "mechanism";
type PaletteId = "reference" | "royal" | "glacial";

type SceneState = {
  product: ProductId;
  viewMode: ViewMode;
  assemblyOpen: boolean;
  exploded: number;
  rotation: number;
  autoRotate: boolean;
  clearanceVisible: boolean;
  labelsVisible: boolean;
  lightRig: boolean;
  palette: PaletteId;
};

const PRODUCT_INFO = {
  C: {
    name: "Faceted Dome",
    code: "C / GEODE",
    description: "A low-poly geodesic crown over a restrained twelve-sided base.",
    depth: "+25%",
    geometry: "Triangulated shell",
    model: "/models/c-geode.glb",
  },
  D: {
    name: "Meteorite",
    code: "D / IMPACT",
    description: "An asymmetric boulder profile with a broad crown and cratered planes.",
    depth: "+40%",
    geometry: "Organic impact body",
    model: "/models/d-meteorite.glb",
  },
  E: {
    name: "Monolith",
    code: "E / STRATA",
    description: "A tall, stepped silhouette with machined reveals and a weighted stance.",
    depth: "+65%",
    geometry: "Stepped decagonal body",
    model: "/models/e-monolith.glb",
  },
} as const;

const GEM_LEGEND = [
  { id: "emerald", label: "Emerald", color: "#25c58a" },
  { id: "amethyst", label: "Amethyst", color: "#9d63ef" },
  { id: "ruby", label: "Ruby", color: "#ec315a" },
  { id: "smoky", label: "Smoky quartz", color: "#9a806d" },
  { id: "quartz", label: "Quartz", color: "#cdd9ed" },
  { id: "citrine", label: "Citrine", color: "#e7b13a" },
  { id: "tourmaline", label: "Tourmaline", color: "#38a8a0" },
] as const;

const PALETTES: Record<PaletteId, Record<string, number>> = {
  reference: {
    emerald: 0x18b879,
    amethyst: 0x8645d6,
    ruby: 0xd9254f,
    smoky: 0x6f584c,
    quartz: 0xc8d7e8,
    citrine: 0xe1a828,
    tourmaline: 0x238b86,
  },
  royal: {
    emerald: 0x0ecb83,
    amethyst: 0x7630d9,
    ruby: 0xf1265b,
    smoky: 0x463d49,
    quartz: 0xe4ddf5,
    citrine: 0xc6922a,
    tourmaline: 0x176d65,
  },
  glacial: {
    emerald: 0x18a984,
    amethyst: 0x7768d9,
    ruby: 0xbd4466,
    smoky: 0x65747b,
    quartz: 0xbde6ef,
    citrine: 0xb9bd73,
    tourmaline: 0x2bb8b8,
  },
};

const PRODUCT_ENTRIES = Object.entries(PRODUCT_INFO) as [ProductId, (typeof PRODUCT_INFO)[ProductId]][];

function gemIdFromName(name: string) {
  const lower = name.toLowerCase();
  return GEM_LEGEND.find((gem) => lower.includes(`_${gem.id}_`))?.id;
}

function normalizedModel(root: THREE.Object3D) {
  root.updateMatrixWorld(true);
  let bounds = new THREE.Box3().setFromObject(root);
  const size = bounds.getSize(new THREE.Vector3());
  const footprint = Math.max(size.x, size.z);

  // Normalize every independent GLB to one product footprint so exterior and
  // mechanism views share the same studio and camera scale.
  if (footprint > 0) {
    root.scale.multiplyScalar(64 / footprint);
    root.updateMatrixWorld(true);
    bounds = new THREE.Box3().setFromObject(root);
  }

  const center = bounds.getCenter(new THREE.Vector3());
  root.position.x -= center.x;
  root.position.y -= bounds.min.y;
  root.position.z -= center.z;
  root.updateMatrixWorld(true);
  return root;
}

function styleExterior(root: THREE.Object3D, product: ProductId) {
  const productColors: Record<ProductId, number[]> = {
    C: [0x263034, 0x354044, 0x465155, 0x161c1e],
    D: [0x2a302e, 0x3c4541, 0x151a18],
    E: [0x2a3135, 0x3c4549, 0x50595c, 0x131718],
  };

  root.traverse((node) => {
    if (!(node instanceof THREE.Mesh)) return;
    node.castShadow = true;
    node.receiveShadow = true;

    const hadMaterialArray = Array.isArray(node.material);
    const existing = hadMaterialArray ? node.material : [node.material];
    const styled = existing.map((material, index) => {
      const reveal = /seam|reveal/i.test(node.name) || /socket|shadow/i.test(material.name);
      return new THREE.MeshStandardMaterial({
        name: material.name,
        color: reveal ? 0x080b0b : productColors[product][index % productColors[product].length],
        metalness: product === "D" ? 0.12 : 0.4,
        roughness: product === "D" ? 0.78 : product === "E" ? 0.44 : 0.54,
      });
    });
    node.material = hadMaterialArray ? styled : styled[0];
  });
}

function styleMechanism(root: THREE.Object3D, gemMeshes: THREE.Mesh[]) {
  root.traverse((node) => {
    if (!(node instanceof THREE.Mesh)) return;
    node.castShadow = true;
    node.receiveShadow = true;

    const gemId = gemIdFromName(node.name);
    const isGem = gemId && /growth|specimen|raw_matrix/i.test(node.name);
    if (isGem) {
      node.userData.gemId = gemId;
      node.userData.isMatrix = /raw_matrix/i.test(node.name);
      gemMeshes.push(node);
      return;
    }

    const lowerName = `${node.name} ${Array.isArray(node.material) ? "" : node.material.name}`.toLowerCase();
    const isMetalEdge = /rim|lip|line|bearing|machined/.test(lowerName);
    const isOpening = /opening|socket|recess|undercut/.test(lowerName);
    node.material = new THREE.MeshStandardMaterial({
      color: isOpening ? 0x020303 : isMetalEdge ? 0x3b4448 : 0x0c1113,
      metalness: isOpening ? 0.2 : 0.64,
      roughness: isOpening ? 0.88 : isMetalEdge ? 0.3 : 0.44,
    });
  });
}

function applyGemPalette(meshes: THREE.Mesh[], palette: PaletteId) {
  for (const mesh of meshes) {
    const gemId = mesh.userData.gemId as string | undefined;
    if (!gemId) continue;
    const base = PALETTES[palette][gemId] ?? 0xffffff;
    const matrix = Boolean(mesh.userData.isMatrix);
    const color = new THREE.Color(base);
    if (matrix) color.multiplyScalar(0.46);

    mesh.material = new THREE.MeshPhysicalMaterial({
      color,
      roughness: matrix ? 0.52 : 0.18,
      metalness: matrix ? 0.03 : 0.08,
      transmission: matrix ? 0.03 : 0.2,
      thickness: matrix ? 0.4 : 1.4,
      ior: 1.62,
      clearcoat: matrix ? 0.18 : 0.86,
      clearcoatRoughness: matrix ? 0.38 : 0.1,
      attenuationColor: color,
      attenuationDistance: 18,
    });
  }
}

function makeEnvelope(radius: number, width: number, color: number) {
  const mesh = new THREE.Mesh(
    new THREE.TorusGeometry(radius, width, 8, 128),
    new THREE.MeshBasicMaterial({
      color,
      transparent: true,
      opacity: 0.34,
      depthWrite: false,
      toneMapped: false,
    }),
  );
  mesh.rotation.x = Math.PI / 2;
  mesh.renderOrder = 5;
  return mesh;
}

export default function GrinderLab() {
  const canvasMountRef = useRef<HTMLDivElement>(null);
  const resetCameraRef = useRef<() => void>(() => undefined);
  const labelElementsRef = useRef<Record<string, HTMLSpanElement | null>>({});

  const [product, setProduct] = useState<ProductId>("D");
  const [viewMode, setViewMode] = useState<ViewMode>("exterior");
  const [assemblyOpen, setAssemblyOpen] = useState(false);
  const [exploded, setExploded] = useState(0);
  const [rotation, setRotation] = useState(18);
  const [autoRotate, setAutoRotate] = useState(false);
  const [clearanceVisible, setClearanceVisible] = useState(false);
  const [labelsVisible, setLabelsVisible] = useState(true);
  const [lightRig, setLightRig] = useState(false);
  const [palette, setPalette] = useState<PaletteId>("reference");
  const [loadProgress, setLoadProgress] = useState(0);
  const [loadError, setLoadError] = useState<string | null>(null);

  const sceneStateRef = useRef<SceneState>({
    product,
    viewMode,
    assemblyOpen,
    exploded,
    rotation,
    autoRotate,
    clearanceVisible,
    labelsVisible,
    lightRig,
    palette,
  });

  useEffect(() => {
    sceneStateRef.current = {
      product,
      viewMode,
      assemblyOpen,
      exploded,
      rotation,
      autoRotate,
      clearanceVisible,
      labelsVisible,
      lightRig,
      palette,
    };
  }, [product, viewMode, assemblyOpen, exploded, rotation, autoRotate, clearanceVisible, labelsVisible, lightRig, palette]);

  const selectedProduct = PRODUCT_INFO[product];
  useEffect(() => {
    const mount = canvasMountRef.current;
    if (!mount) return;

    let cancelled = false;
    let animationFrame = 0;
    let lastPalette: PaletteId | null = null;
    let autoAngle = 0;

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x060806);
    scene.fog = new THREE.FogExp2(0x060806, 0.0042);

    const camera = new THREE.PerspectiveCamera(35, 1, 0.1, 600);
    const cameraHome = new THREE.Vector3(92, 76, 116);
    const cameraTarget = new THREE.Vector3(0, 12, 0);
    camera.position.copy(cameraHome);

    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false, powerPreference: "high-performance" });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.8));
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.15;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    mount.replaceChildren(renderer.domElement);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.065;
    controls.enablePan = false;
    controls.minDistance = 70;
    controls.maxDistance = 230;
    controls.minPolarAngle = 0.32;
    controls.maxPolarAngle = 1.48;
    controls.target.copy(cameraTarget);

    resetCameraRef.current = () => {
      camera.position.copy(cameraHome);
      controls.target.copy(cameraTarget);
      controls.update();
    };

    scene.add(new THREE.HemisphereLight(0xc7e6ff, 0x0b0905, 1.55));

    const key = new THREE.DirectionalLight(0xf4f1df, 4.4);
    key.position.set(-70, 115, 55);
    key.castShadow = true;
    key.shadow.mapSize.set(2048, 2048);
    key.shadow.camera.near = 20;
    key.shadow.camera.far = 280;
    key.shadow.camera.left = -90;
    key.shadow.camera.right = 90;
    key.shadow.camera.top = 90;
    key.shadow.camera.bottom = -90;
    scene.add(key);

    const rim = new THREE.DirectionalLight(0x758cff, 3.0);
    rim.position.set(85, 62, -85);
    scene.add(rim);

    const gemLight = new THREE.PointLight(0xa8ffe8, 1900, 185, 2);
    gemLight.position.set(-38, 55, -15);
    scene.add(gemLight);

    const inspectionRig = new THREE.Group();
    const inspectionColors = [0xffffff, 0xdce9ff, 0xffead7, 0xd7fff1];
    for (let index = 0; index < 8; index += 1) {
      const angle = (index / 8) * Math.PI * 2;
      const inspectionLight = new THREE.DirectionalLight(inspectionColors[index % inspectionColors.length], 0.78);
      inspectionLight.position.set(
        Math.cos(angle) * 92,
        index % 2 === 0 ? 42 : 68,
        Math.sin(angle) * 92,
      );
      inspectionRig.add(inspectionLight);
    }
    const topInspectionLight = new THREE.DirectionalLight(0xffffff, 1.8);
    topInspectionLight.position.set(0, 125, 0);
    inspectionRig.add(topInspectionLight);
    inspectionRig.visible = false;
    scene.add(inspectionRig);

    const mat = new THREE.Mesh(
      new THREE.BoxGeometry(178, 2.4, 126, 1, 1, 1),
      new THREE.MeshStandardMaterial({ color: 0x0a0c0a, metalness: 0.06, roughness: 0.96 }),
    );
    mat.position.y = -2.2;
    mat.receiveShadow = true;
    scene.add(mat);

    const stageHalo = new THREE.Mesh(
      new THREE.RingGeometry(42, 64, 96),
      new THREE.MeshBasicMaterial({ color: 0x65765d, transparent: true, opacity: 0.07, side: THREE.DoubleSide }),
    );
    stageHalo.rotation.x = -Math.PI / 2;
    stageHalo.position.y = -0.94;
    scene.add(stageHalo);

    const particleGeometry = new THREE.BufferGeometry();
    const particlePositions: number[] = [];
    for (let index = 0; index < 150; index += 1) {
      const angle = index * 2.399963;
      const radius = 35 + ((index * 47) % 115);
      particlePositions.push(Math.cos(angle) * radius, 4 + ((index * 31) % 75), Math.sin(angle) * radius);
    }
    particleGeometry.setAttribute("position", new THREE.Float32BufferAttribute(particlePositions, 3));
    const particles = new THREE.Points(
      particleGeometry,
      new THREE.PointsMaterial({ color: 0xa7b39c, size: 0.32, transparent: true, opacity: 0.22, depthWrite: false }),
    );
    scene.add(particles);

    const productStage = new THREE.Group();
    const mechanismStage = new THREE.Group();
    scene.add(productStage, mechanismStage);

    const exteriors = new Map<ProductId, THREE.Group>();
    const exteriorMovingParts = new Map<ProductId, { node: THREE.Object3D; baseY: number; factor: number }[]>();
    const embeddedInteriors = new Map<ProductId, {
      lower: THREE.Group;
      lid: THREE.Group;
      lowerY: number;
      lidY: number;
      reveal: number;
    }>();
    const gemMeshes: THREE.Mesh[] = [];
    const gemAnchors = new Map<string, THREE.Object3D>();
    const lidPivot = new THREE.Group();
    const lowerPivot = new THREE.Group();
    let mechanismLidSource: THREE.Object3D | null = null;
    let mechanismLowerSource: THREE.Object3D | null = null;
    mechanismStage.add(lidPivot, lowerPivot);

    const lidGuides = new THREE.Group();
    const lowerGuides = new THREE.Group();
    const lidEnvelope = makeEnvelope(17, 2.9, 0xc66cff);
    const lowerInnerEnvelope = makeEnvelope(7.75, 1.75, 0x67dbff);
    const lowerOuterEnvelope = makeEnvelope(24.6, 2.65, 0x67dbff);
    lidEnvelope.position.y = 5.9;
    lowerInnerEnvelope.position.y = 5.9;
    lowerOuterEnvelope.position.y = 5.9;
    lidGuides.add(lidEnvelope);
    lowerGuides.add(lowerInnerEnvelope, lowerOuterEnvelope);
    lidPivot.add(lidGuides);
    lowerPivot.add(lowerGuides);

    const manager = new THREE.LoadingManager();
    manager.onProgress = (_url, loaded, total) => setLoadProgress(Math.round((loaded / total) * 100));
    const loader = new GLTFLoader(manager);

    const loadScene = async (url: string) => {
      const gltf = await loader.loadAsync(url);
      return normalizedModel(gltf.scene);
    };

    const identifyMovingParts = (root: THREE.Object3D, id: ProductId) => {
      const parts: { node: THREE.Object3D; baseY: number; factor: number }[] = [];
      root.traverse((node) => {
        const name = node.name.toLowerCase();
        let factor = 0;
        if (id === "C" && name.includes("faceted_dome")) factor = 1;
        if (id === "D" && name.includes("eroded_lid")) factor = 1;
        if (id === "E" && name.includes("monolith_lid")) factor = 1;
        if (id === "E" && name.includes("lid_reveal")) factor = 0.72;
        if (id === "E" && name.includes("monolith_middle")) factor = 0.42;
        if (factor > 0) parts.push({ node, baseY: node.position.y, factor });
      });
      exteriorMovingParts.set(id, parts);
    };

    Promise.all([
      ...PRODUCT_ENTRIES.map(async ([id, info]) => {
        const model = await loadScene(info.model);
        styleExterior(model, id);
        const wrapper = new THREE.Group();
        wrapper.name = `${id}_EXTERIOR_WRAPPER`;
        wrapper.add(model);
        wrapper.visible = false;
        exteriors.set(id, wrapper);
        productStage.add(wrapper);
        identifyMovingParts(model, id);
      }),
      loadScene("/models/mechanism-lid.glb").then((model) => {
        styleMechanism(model, gemMeshes);
        mechanismLidSource = model;
        lidPivot.add(model);
      }),
      loadScene("/models/mechanism-lower.glb").then((model) => {
        styleMechanism(model, gemMeshes);
        mechanismLowerSource = model;
        lowerPivot.add(model);
      }),
    ])
      .then(() => {
        if (cancelled) return;
        if (!mechanismLidSource || !mechanismLowerSource) {
          throw new Error("The embedded gemstone mechanism could not be assembled.");
        }

        const interiorScale: Record<ProductId, number> = { C: 0.72, D: 0.74, E: 0.68 };
        const lidSeatRatio: Record<ProductId, number> = { C: 0.54, D: 0.56, E: 0.61 };
        for (const [id, wrapper] of exteriors) {
          const lowerCarrier = new THREE.Group();
          const lidCarrier = new THREE.Group();
          const lowerInsert = mechanismLowerSource.clone(true);
          const lidInsert = mechanismLidSource.clone(true);
          styleMechanism(lowerInsert, gemMeshes);
          styleMechanism(lidInsert, gemMeshes);
          lowerCarrier.add(lowerInsert);
          lidCarrier.add(lidInsert);

          const shellSize = new THREE.Box3().setFromObject(wrapper).getSize(new THREE.Vector3());
          const lowerY = Math.max(2.4, shellSize.y * 0.085);
          const lidY = shellSize.y * lidSeatRatio[id];
          lowerCarrier.scale.setScalar(interiorScale[id]);
          lidCarrier.scale.setScalar(interiorScale[id]);
          lowerCarrier.position.y = lowerY;
          lidCarrier.position.y = lidY;
          lidCarrier.rotation.x = Math.PI;
          lowerCarrier.visible = false;
          lidCarrier.visible = false;
          wrapper.add(lowerCarrier, lidCarrier);
          embeddedInteriors.set(id, { lower: lowerCarrier, lid: lidCarrier, lowerY, lidY, reveal: 0 });
        }

        applyGemPalette(gemMeshes, sceneStateRef.current.palette);
        lastPalette = sceneStateRef.current.palette;

        for (const gem of GEM_LEGEND) {
          const anchor = gemMeshes.find((mesh) => {
            const name = mesh.name.toLowerCase();
            return mesh.userData.gemId === gem.id && (/specimen/.test(name) || /growth_1/.test(name));
          });
          if (anchor) gemAnchors.set(gem.id, anchor);
        }

        setLoadProgress(100);
      })
      .catch((error: unknown) => {
        if (cancelled) return;
        setLoadError(error instanceof Error ? error.message : "The model could not be loaded.");
      });

    const resize = () => {
      const width = mount.clientWidth;
      const height = mount.clientHeight;
      if (!width || !height) return;
      camera.aspect = width / height;
      camera.updateProjectionMatrix();
      renderer.setSize(width, height, false);
    };
    const resizeObserver = new ResizeObserver(resize);
    resizeObserver.observe(mount);
    resize();

    const clock = new THREE.Clock();
    const scratchPosition = new THREE.Vector3();
    const damp = (current: number, target: number, delta: number, speed = 7) =>
      THREE.MathUtils.lerp(current, target, 1 - Math.exp(-speed * delta));

    const render = () => {
      const delta = Math.min(clock.getDelta(), 0.05);
      const state = sceneStateRef.current;
      controls.update();
      inspectionRig.visible = state.lightRig;
      inspectionRig.rotation.y += state.lightRig ? delta * 0.08 : 0;
      renderer.toneMappingExposure = damp(renderer.toneMappingExposure, state.lightRig ? 1.42 : 1.15, delta, 3.5);

      productStage.visible = state.viewMode === "exterior";
      mechanismStage.visible = state.viewMode === "mechanism";

      for (const [id, wrapper] of exteriors) {
        wrapper.visible = state.viewMode === "exterior" && id === state.product;
        if (!wrapper.visible) continue;
        if (state.autoRotate) autoAngle += delta * 0.34;
        const rotationTarget = THREE.MathUtils.degToRad(state.rotation) + autoAngle;
        wrapper.rotation.y = damp(wrapper.rotation.y, rotationTarget, delta, 5.2);

        const openLift = state.assemblyOpen ? (id === "E" ? 20 : 13) : 0;
        const explodeLift = state.exploded * (id === "E" ? 0.25 : 0.15);
        for (const part of exteriorMovingParts.get(id) ?? []) {
          part.node.position.y = damp(part.node.position.y, part.baseY + (openLift + explodeLift) * part.factor, delta);
        }

        const embedded = embeddedInteriors.get(id);
        if (embedded) {
          const revealTarget = state.assemblyOpen || state.exploded > 0 ? 1 : 0;
          const explodeProgress = state.exploded / 100;
          embedded.reveal = damp(embedded.reveal, revealTarget, delta, 8);
          const showInterior = revealTarget > 0 || embedded.reveal > 0.12;
          embedded.lower.visible = showInterior;
          embedded.lid.visible = showInterior;

          const lowerExplodeX = id === "E" ? 42 : 8;
          const lowerExplodeZ = id === "E" ? 20 : 0;
          const lidExplodeX = id === "E" ? -58 : -18;
          const lidExplodeZ = id === "E" ? 24 : 5;
          const monolithOpenBlend = 1 - explodeProgress;
          const monolithOpenOnly = id === "E" && state.assemblyOpen ? monolithOpenBlend * monolithOpenBlend : 0;
          const monolithOpenLift = id === "E" && state.assemblyOpen ? 4.5 + monolithOpenOnly * 3 : 0;
          embedded.lower.position.x = damp(embedded.lower.position.x, explodeProgress * lowerExplodeX + monolithOpenOnly * 40, delta, 5.5);
          embedded.lower.position.y = damp(
            embedded.lower.position.y,
            embedded.lowerY + monolithOpenLift + explodeProgress * (id === "E" ? 6 : 3.2),
            delta,
            5.5,
          );
          embedded.lower.position.z = damp(embedded.lower.position.z, explodeProgress * lowerExplodeZ + monolithOpenOnly * 18, delta, 5.5);
          embedded.lid.position.x = damp(embedded.lid.position.x, explodeProgress * lidExplodeX - monolithOpenOnly * 50, delta, 5.5);
          embedded.lid.position.y = damp(
            embedded.lid.position.y,
            embedded.lidY + (openLift + explodeLift) * 0.92 - explodeProgress * 4,
            delta,
            5.5,
          );
          embedded.lid.position.z = damp(embedded.lid.position.z, explodeProgress * lidExplodeZ + monolithOpenOnly * 20, delta, 5.5);
          const lidOpenAngle = id === "E" && state.assemblyOpen ? 1.05 : Math.PI;
          embedded.lid.rotation.x = damp(
            embedded.lid.rotation.x,
            THREE.MathUtils.lerp(lidOpenAngle, 0.18, explodeProgress),
            delta,
            5.5,
          );
          embedded.lid.rotation.z = damp(embedded.lid.rotation.z, explodeProgress * -0.12, delta, 5.5);
        }
      }

      if (state.viewMode === "mechanism") {
        if (state.autoRotate) autoAngle += delta * 0.42;
        const separation = 35 + state.exploded * 0.2;
        const lidX = state.assemblyOpen ? -separation : 0;
        const lowerX = state.assemblyOpen ? separation : 0;
        const lidY = state.assemblyOpen ? 0 : 23 + state.exploded * 0.22;
        const lidFlip = state.assemblyOpen ? 0 : Math.PI;

        lidPivot.position.x = damp(lidPivot.position.x, lidX, delta);
        lidPivot.position.y = damp(lidPivot.position.y, lidY, delta);
        lowerPivot.position.x = damp(lowerPivot.position.x, lowerX, delta);
        lowerPivot.position.y = damp(lowerPivot.position.y, 0, delta);
        lidPivot.rotation.x = damp(lidPivot.rotation.x, lidFlip, delta, 5.5);
        lidPivot.rotation.y = damp(
          lidPivot.rotation.y,
          THREE.MathUtils.degToRad(state.rotation) + autoAngle,
          delta,
          5.2,
        );
        lowerPivot.rotation.y = damp(lowerPivot.rotation.y, state.autoRotate ? autoAngle * 0.18 : 0, delta, 5.2);
      }

      lidGuides.visible = state.clearanceVisible;
      lowerGuides.visible = state.clearanceVisible;
      if (lastPalette !== state.palette) {
        applyGemPalette(gemMeshes, state.palette);
        lastPalette = state.palette;
      }

      scene.updateMatrixWorld(true);
      for (const gem of GEM_LEGEND) {
        const element = labelElementsRef.current[gem.id];
        const anchor = gemAnchors.get(gem.id);
        if (!element || !anchor || state.viewMode !== "mechanism" || !state.labelsVisible || !state.assemblyOpen) {
          if (element) element.style.opacity = "0";
          continue;
        }

        anchor.getWorldPosition(scratchPosition);
        scratchPosition.y += 5;
        scratchPosition.project(camera);
        const visible = scratchPosition.z > -1 && scratchPosition.z < 1;
        element.style.opacity = visible ? "1" : "0";
        element.style.left = `${(scratchPosition.x * 0.5 + 0.5) * mount.clientWidth}px`;
        element.style.top = `${(-scratchPosition.y * 0.5 + 0.5) * mount.clientHeight}px`;
      }

      particles.rotation.y += delta * 0.012;
      renderer.render(scene, camera);
      animationFrame = requestAnimationFrame(render);
    };
    animationFrame = requestAnimationFrame(render);

    return () => {
      cancelled = true;
      cancelAnimationFrame(animationFrame);
      resizeObserver.disconnect();
      controls.dispose();
      scene.traverse((node) => {
        if (node instanceof THREE.Mesh || node instanceof THREE.Points) {
          node.geometry.dispose();
          const materials = Array.isArray(node.material) ? node.material : [node.material];
          materials.forEach((material) => material.dispose());
        }
      });
      renderer.dispose();
      mount.replaceChildren();
      resetCameraRef.current = () => undefined;
    };
  }, []);

  const changeMode = (nextMode: ViewMode) => {
    setViewMode(nextMode);
    setAssemblyOpen(nextMode === "mechanism");
    setExploded(0);
  };

  return (
    <main className="lab-shell">
      <header className="topbar">
        <div className="brand-block" aria-label="Gemstone Grinder Lab">
          <span className="brand-mark" aria-hidden="true"><i /><i /><i /></span>
          <span className="brand-name">Lithic</span>
          <span className="brand-edition">Concept 01</span>
        </div>

        <div className="mode-switch" aria-label="View mode">
          <button className={viewMode === "exterior" ? "active" : ""} onClick={() => changeMode("exterior")}>
            Exterior
          </button>
          <button className={viewMode === "mechanism" ? "active" : ""} onClick={() => changeMode("mechanism")}>
            Gemstone interior
          </button>
        </div>

        <div className="build-status">
          <span className="status-pulse" />
          V5 geometry live
        </div>
      </header>

      <section className="viewer-shell">
        <div className="ambient-number" aria-hidden="true">{product}</div>
        <div className="canvas-wrap" ref={canvasMountRef} aria-label="Interactive three-dimensional grinder model" />

        {GEM_LEGEND.map((gem) => (
          <span
            className="gem-label"
            key={gem.id}
            ref={(element) => { labelElementsRef.current[gem.id] = element; }}
          >
            <i style={{ backgroundColor: gem.color }} />
            {gem.label}
          </span>
        ))}

        {loadProgress < 100 && !loadError && (
          <div className="loading-panel" role="status">
            <span>Loading V5 geometry</span>
            <div className="loading-track"><i style={{ width: `${loadProgress}%` }} /></div>
            <strong>{loadProgress}%</strong>
          </div>
        )}
        {loadError && <div className="loading-panel error" role="alert">Model error: {loadError}</div>}

        <nav className="product-rail" aria-label="Product and internal design views">
          <span className="rail-label">Design views</span>
          {PRODUCT_ENTRIES.map(([id, info]) => (
            <button
              key={id}
              className={viewMode === "exterior" && product === id ? "product-button active" : "product-button"}
              onClick={() => { setProduct(id); changeMode("exterior"); }}
              aria-pressed={viewMode === "exterior" && product === id}
            >
              <span>{id}</span>
              <span><strong>{info.name}</strong><small>{info.geometry}</small></span>
            </button>
          ))}
          <button
            className={viewMode === "mechanism" ? "product-button interior-button active" : "product-button interior-button"}
            onClick={() => changeMode("mechanism")}
            aria-pressed={viewMode === "mechanism"}
          >
            <span aria-hidden="true">✦</span>
            <span><strong>Gemstone interior</strong><small>14 intermeshing cutters</small></span>
          </button>
        </nav>

        <aside className="inspector-panel">
          <div className="eyebrow-row">
            <span>{viewMode === "exterior" ? selectedProduct.code : "CORE / INTERMESH"}</span>
            <span className="revision-chip">V5</span>
          </div>
          <h1>{viewMode === "exterior" ? selectedProduct.name : "Gemstone mechanism"}</h1>
          <p>
            {viewMode === "exterior"
              ? selectedProduct.description
              : "Two offset radial lanes let fourteen irregular cutters pass face-to-face without occupying the entire chamber."}
          </p>

          {viewMode === "exterior" ? (
            <div className="metric-grid">
              <div><span>Vertical study</span><strong>{selectedProduct.depth}</strong></div>
              <div><span>Body logic</span><strong>{selectedProduct.geometry}</strong></div>
              <div><span>Finish</span><strong>Mineral charcoal</strong></div>
              <div><span>Interior</span><strong>Embedded 14-gem core</strong></div>
            </div>
          ) : (
            <>
              <div className="metric-grid mechanism-metrics">
                <div><span>Lid cutters</span><strong>06</strong></div>
                <div><span>Lower cutters</span><strong>08</strong></div>
                <div><span>Min. radial gap</span><strong className="pass">2.23 mm</strong></div>
                <div><span>Axial intermesh</span><strong className="review">7.32 mm</strong></div>
              </div>
              <div className="gem-key" aria-label="Gemstone key">
                {GEM_LEGEND.map((gem) => (
                  <span key={gem.id}><i style={{ backgroundColor: gem.color }} />{gem.label}</span>
                ))}
              </div>
            </>
          )}

          <div className="inspector-actions">
            <button onClick={() => resetCameraRef.current()}>
              <span aria-hidden="true">↺</span> Reset camera
            </button>
            <span>Drag to orbit · Scroll to zoom</span>
          </div>
        </aside>

        <div className="control-dock">
          <div className="primary-controls">
            <button className="assembly-button" onClick={() => setAssemblyOpen((value) => !value)}>
              <span className={assemblyOpen ? "assembly-icon open" : "assembly-icon"}><i /><i /></span>
              {assemblyOpen ? (viewMode === "exterior" ? "Close shell" : "Close faces") : (viewMode === "exterior" ? "Open shell" : "Open faces")}
            </button>
            <label className="slider-control">
              <span><b>Rotate</b><output>{rotation}°</output></span>
              <input type="range" min="-180" max="180" value={rotation} onChange={(event) => setRotation(Number(event.target.value))} />
            </label>
            <label className="slider-control">
              <span><b>Explode</b><output>{exploded}%</output></span>
              <input type="range" min="0" max="100" value={exploded} onChange={(event) => setExploded(Number(event.target.value))} />
            </label>
          </div>

          <div className="secondary-controls">
            <label className="palette-select">
              <span>Gem palette</span>
              <select value={palette} onChange={(event) => setPalette(event.target.value as PaletteId)}>
                <option value="reference">V5 reference</option>
                <option value="royal">Royal mineral</option>
                <option value="glacial">Glacial spectrum</option>
              </select>
            </label>
            <button className={lightRig ? "toggle light-toggle active" : "toggle light-toggle"} onClick={() => setLightRig((value) => !value)} aria-pressed={lightRig}>
              <i /> 360° lights
            </button>
            <button className={autoRotate ? "toggle active" : "toggle"} onClick={() => setAutoRotate((value) => !value)} aria-pressed={autoRotate}>
              <i /> Auto rotate
            </button>
            <button className={clearanceVisible ? "toggle active" : "toggle"} onClick={() => setClearanceVisible((value) => !value)} aria-pressed={clearanceVisible}>
              <i /> Clearance lanes
            </button>
            <button className={labelsVisible ? "toggle active" : "toggle"} onClick={() => setLabelsVisible((value) => !value)} aria-pressed={labelsVisible}>
              <i /> Gem labels
            </button>
          </div>
        </div>

        <div className="prototype-note">
          <span>Interactive visual prototype</span>
          <span>Physical validation pending</span>
        </div>
      </section>
    </main>
  );
}
