"""Livraison d'une pièce build123d : exports + rendus + visionneuse.

Usage depuis un script de pièce :
    from outils.livrer import livrer
    livrer(piece, "nom-de-la-piece", dossier_pieces / "nom-de-la-piece")

Produit dans le dossier :
    <nom>.step   -> à ouvrir dans Fusion 360 (solide B-rep, éditable)
    <nom>.stl    -> pour le trancheur
    <nom>.3mf    -> pour le trancheur (unités en mm incluses)
    <nom>-vues.png -> planche 4 vues (iso, face, dessus, côté) avec cotes d'encombrement
    <nom>-viewer.html -> visionneuse 3D autonome (three.js via CDN, modèle embarqué)
"""
from __future__ import annotations

import base64
import json
from pathlib import Path

import numpy as np
import pyvista as pv
from build123d import Mesher, Part, export_step, export_stl

pv.OFF_SCREEN = True


def _infos(piece: Part) -> dict:
    bb = piece.bounding_box()
    return {
        "x": round(bb.size.X, 2),
        "y": round(bb.size.Y, 2),
        "z": round(bb.size.Z, 2),
        "volume_cm3": round(piece.volume / 1000, 2),
        "valide": bool(piece.is_valid),
    }


def _rendu(stl: Path, png: Path, titre: str, infos: dict) -> None:
    mesh = pv.read(str(stl))
    vues = [
        ("Isométrique", "iso"),
        ("Face (avant)", "xz"),
        ("Dessus", "xy"),
        ("Côté droit", "yz"),
    ]
    p = pv.Plotter(off_screen=True, shape=(2, 2), window_size=(1600, 1200), border=False)
    for i, (nom, vue) in enumerate(vues):
        p.subplot(i // 2, i % 2)
        p.set_background("white")
        p.add_mesh(mesh, color="#e8833a", smooth_shading=False, specular=0.3,
                   show_edges=False)
        p.add_mesh(mesh.extract_feature_edges(feature_angle=30, boundary_edges=True,
                                              non_manifold_edges=False, manifold_edges=False),
                   color="#3a2a1a", line_width=1.5)
        if vue == "iso":
            p.view_isometric()
        elif vue == "xz":
            p.view_xz()
        elif vue == "xy":
            p.view_xy()
        else:
            p.view_yz()
        p.enable_parallel_projection() if vue != "iso" else None
        p.reset_camera()
        p.camera.zoom(0.9)
        p.add_text(nom, font_size=12, color="black", position="upper_left")
        if i == 0:
            p.add_text(
                f"{titre}\n{infos['x']} x {infos['y']} x {infos['z']} mm   "
                f"{infos['volume_cm3']} cm3",
                font_size=10, color="#444444", position="lower_left")
        p.show_axes()
    p.screenshot(str(png))
    p.close()


VIEWER = """<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><title>__TITRE__</title>
<style>html,body{margin:0;height:100%;background:#f4f1ec;font-family:system-ui,sans-serif}
#info{position:absolute;top:10px;left:12px;background:#fffd;padding:8px 12px;border-radius:8px;font-size:14px}
canvas{display:block}</style></head><body>
<div id="info"><b>__TITRE__</b><br>__DIM__<br><small>Clic gauche : tourner · molette : zoom · clic droit : déplacer</small></div>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.min.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {STLLoader} from 'three/addons/loaders/STLLoader.js';
const b64="__STL__";
const bin=Uint8Array.from(atob(b64),c=>c.charCodeAt(0)).buffer;
const geo=new STLLoader().parse(bin); geo.computeBoundingBox();
const c=new THREE.Vector3(); geo.boundingBox.getCenter(c); geo.translate(-c.x,-c.y,-c.z);
const size=geo.boundingBox.getSize(new THREE.Vector3()).length();
const scene=new THREE.Scene(); scene.background=new THREE.Color(0xf4f1ec);
const cam=new THREE.PerspectiveCamera(40,innerWidth/innerHeight,size/100,size*20);
cam.up.set(0,0,1); cam.position.set(size,-size,size*0.8);
const r=new THREE.WebGLRenderer({antialias:true}); r.setSize(innerWidth,innerHeight); r.setPixelRatio(devicePixelRatio);
document.body.appendChild(r.domElement);
scene.add(new THREE.HemisphereLight(0xffffff,0x886644,1.2));
const d=new THREE.DirectionalLight(0xffffff,1.5); d.position.set(1,-1,2); scene.add(d);
const m=new THREE.Mesh(geo,new THREE.MeshStandardMaterial({color:0xe8833a,roughness:0.55,metalness:0.05}));
scene.add(m);
scene.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo,30),new THREE.LineBasicMaterial({color:0x3a2a1a})));
const grid=new THREE.GridHelper(Math.ceil(size/10)*20,Math.ceil(size/10)*2,0xbbbbbb,0xdddddd);
grid.rotation.x=Math.PI/2; grid.position.z=geo.boundingBox.min.z; scene.add(grid);
const ctl=new OrbitControls(cam,r.domElement);
addEventListener('resize',()=>{cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();r.setSize(innerWidth,innerHeight)});
(function loop(){requestAnimationFrame(loop);ctl.update();r.render(scene,cam)})();
</script></body></html>"""


def livrer(piece: Part, nom: str, dossier: Path, titre: str | None = None) -> dict:
    dossier = Path(dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    titre = titre or nom
    infos = _infos(piece)
    if not infos["valide"]:
        raise ValueError(f"{nom} : solide invalide, export refusé")

    step = dossier / f"{nom}.step"
    stl = dossier / f"{nom}.stl"
    tmf = dossier / f"{nom}.3mf"
    export_step(piece, str(step))
    export_stl(piece, str(stl), tolerance=0.01, angular_tolerance=0.1)
    mesher = Mesher()
    mesher.add_shape(piece, linear_deflection=0.01, angular_deflection=0.1)
    mesher.write(str(tmf))

    _rendu(stl, dossier / f"{nom}-vues.png", titre, infos)

    html = (VIEWER.replace("__TITRE__", titre)
            .replace("__DIM__", f"{infos['x']} × {infos['y']} × {infos['z']} mm · "
                                f"{infos['volume_cm3']} cm³")
            .replace("__STL__", base64.b64encode(stl.read_bytes()).decode()))
    (dossier / f"{nom}-viewer.html").write_text(html, encoding="utf-8")

    (dossier / f"{nom}-infos.json").write_text(json.dumps(infos, indent=2), encoding="utf-8")
    print(json.dumps({"piece": nom, **infos}, ensure_ascii=False))
    return infos
