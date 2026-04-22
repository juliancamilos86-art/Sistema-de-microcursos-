<?php
$nombre     = "Nicolle Sáenz";
$subtitulo  = "Tejedora Artesana · San Agustín, Huila";
$telefono   = "573015967607";
$instagram  = "https://www.instagram.com/nic0llesaenz/";
$wa_msg     = urlencode("Hola Nicolle 🌿✨ Vi tu portafolio y me enamoré de tu trabajo artesanal. Me gustaría conocer más sobre tus creaciones y precios. ¿Podemos hablar?");
$wa_link    = "https://wa.me/{$telefono}?text={$wa_msg}";

$servicios = [
  ["icono"=>"🪬","titulo"=>"Manillas & Pulseras","desc"=>"Tejidas en macramé, mostacilla y crochet. Cada pieza lleva el espíritu del territorio."],
  ["icono"=>"📿","titulo"=>"Collares & Joyas","desc"=>"Con cristales, piedras preciosas y metales. Minimalismo cargado de historia y belleza."],
  ["icono"=>"🎒","titulo"=>"Mochilas Tejidas","desc"=>"Una narrativa tejida donde el pensamiento toma forma. Su punto de partida es el espiral."],
  ["icono"=>"🧣","titulo"=>"Cuellos & Bufandas","desc"=>"Abrigan los caminos y unen hilos de historias. Hechas con fibras naturales y sintéticas."],
  ["icono"=>"🌿","titulo"=>"Productos Orgánicos","desc"=>"Bálsamo labial, crema hidratante, aceites esenciales, mascarillas y toallas ecológicas."],
  ["icono"=>"✨","titulo"=>"Talleres Creativos","desc"=>"Para niños y adultos. Aprende macramé, crochet y mostacilla en espacios de sanación."],
  ["icono"=>"💎","titulo"=>"Piedras & Cristales","desc"=>"Piedras preciosas, semillas, dijes e insumos para quienes crean con el alma."],
  ["icono"=>"🎨","titulo"=>"Diseños Personalizados","desc"=>"Tu historia tejida a mano. Piezas únicas creadas especialmente para ti."],
];
?>
<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title><?= $nombre ?> · Artesana de San Agustín</title>
<link href="https://fonts.googleapis.com/css2?family=Cinzel+Decorative:wght@400;700&family=Cormorant+Garamond:ital,wght@0,300;0,400;0,600;1,300;1,400&family=Raleway:wght@200;300;400;500&display=swap" rel="stylesheet"/>
<style>
:root {
  --azul:       #050e1f;
  --azul-mid:   #091830;
  --azul-vivo:  #0c2248;
  --oro:        #c9a227;
  --oro-claro:  #e8c84a;
  --oro-suave:  #f5e6a3;
  --crema:      #fdf5dc;
  --tierra:     #7a5c2e;
  --bronce:     #9c6e1b;
  --blanco:     #fffef8;
}
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth}
body{
  font-family:'Cormorant Garamond',Georgia,serif;
  background:var(--azul);
  color:var(--crema);
  overflow-x:hidden;
  cursor:none;
}
#cursor{
  width:14px;height:14px;
  border:2px solid var(--oro);
  border-radius:50%;
  position:fixed;top:0;left:0;
  pointer-events:none;z-index:9999;
  transform:translate(-50%,-50%);
  transition:width .2s,height .2s,border-color .2s,background .2s;
}
#cursor.big{width:34px;height:34px;border-color:var(--oro-claro);background:rgba(201,162,39,.08)}

/* NAV */
nav{
  position:fixed;top:0;width:100%;z-index:800;
  padding:.9rem 2.5rem;
  display:flex;justify-content:space-between;align-items:center;
  background:rgba(5,14,31,.88);
  backdrop-filter:blur(14px);
  border-bottom:1px solid rgba(201,162,39,.2);
}
.nav-logo{font-family:'Cinzel Decorative',serif;font-size:.95rem;color:var(--oro);letter-spacing:.12em}
.nav-links{display:flex;gap:2rem;list-style:none}
.nav-links a{
  font-family:'Raleway',sans-serif;font-weight:300;
  font-size:.75rem;letter-spacing:.18em;text-transform:uppercase;
  color:var(--crema);text-decoration:none;opacity:.8;
  transition:opacity .2s,color .2s;
}
.nav-links a:hover{opacity:1;color:var(--oro-claro)}

/* HERO */
#hero{
  min-height:100vh;
  display:flex;flex-direction:column;
  justify-content:center;align-items:center;
  text-align:center;
  padding:7rem 1.5rem 5rem;
  position:relative;overflow:hidden;
}
#hero::before{
  content:'';position:absolute;inset:0;
  background:
    radial-gradient(ellipse 70% 50% at 50% 40%,rgba(201,162,39,.07) 0%,transparent 70%),
    radial-gradient(ellipse 100% 40% at 50% 100%,rgba(9,24,48,1) 0%,transparent 60%);
  z-index:0;
}
.hero-tag{
  font-family:'Raleway',sans-serif;font-weight:300;
  font-size:.72rem;letter-spacing:.38em;text-transform:uppercase;
  color:var(--oro-claro);margin-bottom:1.2rem;
  position:relative;z-index:1;
  animation:fadeUp .9s ease both;
}
.hero-nombre{
  font-family:'Cinzel Decorative',serif;
  font-size:clamp(2.2rem,7vw,5.2rem);
  color:var(--blanco);line-height:1.1;letter-spacing:.04em;
  position:relative;z-index:1;
  animation:fadeUp .9s .15s ease both;
}
.hero-nombre span{color:var(--oro)}
.hero-subtitulo{
  font-style:italic;font-weight:300;
  font-size:clamp(1rem,2.5vw,1.35rem);
  color:var(--oro-suave);letter-spacing:.06em;
  margin-top:.7rem;margin-bottom:2.5rem;
  position:relative;z-index:1;
  animation:fadeUp .9s .3s ease both;
}
.hero-divider{
  display:flex;align-items:center;gap:1.2rem;
  margin:0 auto 2.2rem;
  width:100%;max-width:440px;
  position:relative;z-index:1;
  animation:fadeUp .9s .4s ease both;
}
.hero-divider::before,.hero-divider::after{
  content:'';flex:1;height:1px;
  background:linear-gradient(90deg,transparent,var(--oro),transparent);
}
.hero-cta{
  display:flex;flex-wrap:wrap;gap:1.2rem;justify-content:center;
  position:relative;z-index:1;
  animation:fadeUp .9s .55s ease both;
}
.btn-oro{
  padding:.9rem 2.5rem;
  background:linear-gradient(135deg,var(--oro),var(--bronce));
  color:var(--azul);font-family:'Raleway',sans-serif;
  font-weight:500;font-size:.8rem;letter-spacing:.22em;text-transform:uppercase;
  border:none;border-radius:2px;text-decoration:none;
  box-shadow:0 4px 30px rgba(201,162,39,.35);
  transition:transform .25s,box-shadow .25s;cursor:none;
}
.btn-oro:hover{transform:translateY(-3px);box-shadow:0 8px 42px rgba(201,162,39,.55)}
.btn-outline{
  padding:.88rem 2.5rem;background:transparent;
  border:1px solid rgba(201,162,39,.5);
  color:var(--oro-suave);font-family:'Raleway',sans-serif;
  font-weight:300;font-size:.8rem;letter-spacing:.22em;text-transform:uppercase;
  border-radius:2px;text-decoration:none;
  transition:border-color .25s,color .25s,background .25s;cursor:none;
}
.btn-outline:hover{border-color:var(--oro-claro);color:var(--oro-claro);background:rgba(201,162,39,.06)}
@keyframes fadeUp{from{opacity:0;transform:translateY(28px)}to{opacity:1;transform:translateY(0)}}

/* SECCIÓN GENÉRICA */
section{position:relative;z-index:1;padding:6rem 1.5rem}
.container{max-width:1100px;margin:0 auto}
.sec-label{
  font-family:'Raleway',sans-serif;font-weight:300;
  font-size:.68rem;letter-spacing:.4em;text-transform:uppercase;
  color:var(--oro);margin-bottom:.5rem;display:block;
}
.sec-titulo{
  font-family:'Cinzel Decorative',serif;
  font-size:clamp(1.4rem,4vw,2.5rem);
  color:var(--blanco);line-height:1.2;margin-bottom:1.5rem;
}
.sec-titulo span{color:var(--oro)}
.sec-texto{
  font-size:1.08rem;line-height:1.95;font-weight:300;
  color:var(--crema);opacity:.88;max-width:680px;
}
.sec-texto em{color:var(--oro-suave);font-style:italic}

/* SOBRE */
#sobre{background:linear-gradient(180deg,var(--azul) 0%,var(--azul-mid) 100%)}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:4rem;align-items:center}
@media(max-width:720px){.grid2{grid-template-columns:1fr}}
.sobre-cita{
  font-size:clamp(1.2rem,2.8vw,1.65rem);
  font-style:italic;font-weight:300;
  color:var(--oro-suave);line-height:1.7;
  border-left:3px solid var(--oro);
  padding-left:1.6rem;margin:2rem 0;
}

/* SERVICIOS */
#servicios{background:var(--azul-mid);position:relative;overflow:hidden}
.grid-servicios{
  display:grid;
  grid-template-columns:repeat(auto-fill,minmax(238px,1fr));
  gap:1.5rem;margin-top:3rem;
}
.card-servicio{
  background:rgba(12,34,72,.6);
  border:1px solid rgba(201,162,39,.18);
  border-radius:4px;padding:2rem 1.6rem;
  position:relative;overflow:hidden;
  transition:transform .3s,border-color .3s,box-shadow .3s;
}
.card-servicio::before{
  content:'';position:absolute;top:0;left:0;right:0;height:2px;
  background:linear-gradient(90deg,transparent,var(--oro),transparent);
  transform:scaleX(0);transition:transform .4s;
}
.card-servicio:hover{transform:translateY(-6px);border-color:rgba(201,162,39,.42);box-shadow:0 12px 40px rgba(0,0,0,.5)}
.card-servicio:hover::before{transform:scaleX(1)}
/* Símbolo esquina Agustiniano */
.card-servicio::after{
  content:'';position:absolute;bottom:10px;right:10px;
  width:26px;height:26px;opacity:.28;
  background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 30 30'%3E%3Cpath d='M15 2Q22 8 28 15Q22 22 15 28Q8 22 2 15Q8 8 15 2Z' fill='none' stroke='%23c9a227' stroke-width='1.2'/%3E%3Ccircle cx='15' cy='15' r='5' fill='none' stroke='%23c9a227' stroke-width='1'/%3E%3Ccircle cx='15' cy='15' r='2' fill='%23c9a227'/%3E%3C/svg%3E") no-repeat center/contain;
}
.card-icono{font-size:2rem;margin-bottom:.9rem}
.card-titulo{font-family:'Cinzel Decorative',serif;font-size:.92rem;color:var(--oro-claro);margin-bottom:.7rem;letter-spacing:.04em}
.card-desc{font-size:.93rem;line-height:1.7;color:var(--crema);opacity:.8;font-weight:300}

/* FILOSOFÍA */
#filosofia{background:var(--azul);text-align:center}
.manifiesto{max-width:760px;margin:0 auto}
.manifiesto p{font-size:clamp(.98rem,2vw,1.15rem);line-height:2;font-weight:300;color:var(--crema);opacity:.9;margin-bottom:1.4rem}
.manifiesto p strong{color:var(--oro-suave);font-weight:400}
.frase-grande{
  font-family:'Cinzel Decorative',serif;
  font-size:clamp(1.1rem,3vw,1.9rem);
  color:var(--oro);line-height:1.5;
  margin:3rem 0;
  text-shadow:0 0 40px rgba(201,162,39,.3);
}

/* CONTACTO */
#contacto{background:linear-gradient(180deg,var(--azul-mid) 0%,var(--azul) 100%);text-align:center}
.contacto-card{
  max-width:680px;margin:0 auto;
  background:rgba(9,24,48,.75);
  border:1px solid rgba(201,162,39,.28);
  border-radius:6px;padding:3.5rem 2.5rem;
  position:relative;backdrop-filter:blur(10px);
}
/* Esquinas Agustinianas */
.contacto-card::before,.contacto-card::after{
  content:'';position:absolute;width:52px;height:52px;
  background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 54 54'%3E%3Cpath d='M4 4L4 28M4 4L28 4' fill='none' stroke='%23c9a227' stroke-width='2'/%3E%3Ccircle cx='4' cy='4' r='3.5' fill='%23c9a227' opacity='.8'/%3E%3Cpath d='M12 14Q20 8 28 14Q20 20 12 14Z' fill='%23c9a227' opacity='.3'/%3E%3Cpath d='M8 8 m0,-6 a6,6 0 1,1-.05,0 m0,4 a4,4 0 1,1-.05,0' fill='none' stroke='%23c9a227' stroke-width='.9' opacity='.5'/%3E%3C/svg%3E") no-repeat center/contain;
}
.contacto-card::before{top:12px;left:12px}
.contacto-card::after{bottom:12px;right:12px;transform:rotate(180deg)}
.contacto-info{display:flex;flex-direction:column;gap:1.3rem;margin:2.2rem 0}
.contacto-fila{display:flex;align-items:center;justify-content:center;gap:.8rem;font-size:1rem;color:var(--crema);opacity:.9}
.contacto-fila span:first-child{font-size:1.4rem}
.btn-wa{
  display:inline-flex;align-items:center;gap:.9rem;
  padding:1.05rem 2.6rem;
  background:linear-gradient(135deg,#1a7a3c,#25a050);
  color:#fff;font-family:'Raleway',sans-serif;
  font-weight:400;font-size:.82rem;letter-spacing:.2em;text-transform:uppercase;
  border-radius:3px;text-decoration:none;
  box-shadow:0 6px 30px rgba(37,160,80,.35);
  transition:transform .25s,box-shadow .25s;cursor:none;margin-bottom:1rem;
}
.btn-wa:hover{transform:translateY(-3px);box-shadow:0 10px 40px rgba(37,160,80,.5)}
.btn-wa svg{width:22px;height:22px;fill:#fff;flex-shrink:0}
.btn-ig{
  display:inline-flex;align-items:center;gap:.9rem;
  padding:.9rem 2.2rem;
  background:linear-gradient(135deg,#833ab4,#fd1d1d,#fcb045);
  color:#fff;font-family:'Raleway',sans-serif;
  font-weight:400;font-size:.8rem;letter-spacing:.2em;text-transform:uppercase;
  border-radius:3px;text-decoration:none;
  box-shadow:0 4px 24px rgba(253,29,29,.25);
  transition:transform .25s;cursor:none;margin-left:.8rem;
}
.btn-ig:hover{transform:translateY(-3px)}
.btn-ig svg{width:20px;height:20px;fill:#fff}

/* FOOTER */
footer{
  background:var(--azul);
  border-top:1px solid rgba(201,162,39,.15);
  text-align:center;padding:2.5rem 1rem;
}
footer p{font-size:.78rem;font-family:'Raleway',sans-serif;font-weight:300;letter-spacing:.1em;color:var(--crema);opacity:.45}
footer span{color:var(--oro);opacity:1}

/* SEPARADORES */
.sep-wave{width:100%;height:34px;overflow:hidden;position:relative}

/* REVEAL */
.reveal{opacity:0;transform:translateY(30px);transition:opacity .7s ease,transform .7s ease}
.reveal.visible{opacity:1;transform:translateY(0)}

/* RESPONSIVE */
@media(max-width:600px){
  nav{padding:.75rem 1rem}
  .nav-links{gap:1rem}
  .nav-links a{font-size:.65rem;letter-spacing:.1em}
  section{padding:4rem 1rem}
  .contacto-card{padding:2rem 1.2rem}
  .btn-ig{margin-left:0;margin-top:.7rem}
}
</style>
</head>
<body>
<div id="cursor"></div>

<!-- ═══ NAV ═══ -->
<nav>
  <div class="nav-logo">NS · San Agustín</div>
  <ul class="nav-links">
    <li><a href="#sobre">Quién Soy</a></li>
    <li><a href="#servicios">Creaciones</a></li>
    <li><a href="#filosofia">Filosofía</a></li>
    <li><a href="#contacto">Contacto</a></li>
  </ul>
</nav>

<!-- ═══ HERO ═══ -->
<section id="hero">

  <!-- SVG de fondo: símbolos San Agustín -->
  <svg style="position:absolute;inset:0;width:100%;height:100%;z-index:0;pointer-events:none" viewBox="0 0 1400 900" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <radialGradient id="glow" cx="50%" cy="50%" r="50%">
        <stop offset="0%" stop-color="#c9a227" stop-opacity=".12"/>
        <stop offset="100%" stop-color="#c9a227" stop-opacity="0"/>
      </radialGradient>
    </defs>

    <!-- Resplandor central -->
    <ellipse cx="700" cy="420" rx="380" ry="260" fill="url(#glow)"/>

    <!-- ESPIRALES AGUSTINIANAS múltiples -->
    <g stroke="#c9a227" fill="none" opacity=".1">
      <path d="M160 450 m0,-100 a100,100 0 1,1-.1,0 m0,70 a70,70 0 1,1-.1,0 m0,45 a45,45 0 1,1-.1,0 m0,28 a28,28 0 1,1-.1,0 m0,16 a16,16 0 1,1-.1,0" stroke-width="1.3"/>
      <path d="M1240 280 m0,-85 a85,85 0 1,1-.1,0 m0,55 a55,55 0 1,1-.1,0 m0,35 a35,35 0 1,1-.1,0 m0,20 a20,20 0 1,1-.1,0" stroke-width="1.2"/>
      <path d="M700 750 m0,-65 a65,65 0 1,1-.1,0 m0,42 a42,42 0 1,1-.1,0 m0,25 a25,25 0 1,1-.1,0" stroke-width="1"/>
      <path d="M1050 650 m0,-48 a48,48 0 1,1-.1,0 m0,30 a30,30 0 1,1-.1,0 m0,18 a18,18 0 1,1-.1,0" stroke-width=".9"/>
      <path d="M360 150 m0,-40 a40,40 0 1,1-.1,0 m0,26 a26,26 0 1,1-.1,0 m0,16 a16,16 0 1,1-.1,0" stroke-width=".9"/>
    </g>

    <!-- ESTATUA AGUSTINIANA izquierda -->
    <g transform="translate(110,430)" stroke="#c9a227" fill="none" stroke-width="1.3" opacity=".08">
      <ellipse cx="0" cy="-100" rx="42" ry="52"/>
      <path d="M-22,-65 Q0,-82 22,-65" stroke-width="1.1"/>
      <circle cx="-14" cy="-90" r="7"/>
      <circle cx="14" cy="-90" r="7"/>
      <path d="M-10,-70 Q0,-60 10,-70"/>
      <rect x="-36" y="-45" width="72" height="95" rx="5"/>
      <path d="M-36,-45 L-62,35 M36,-45 L62,35"/>
      <rect x="-24" y="50" width="22" height="60" rx="4"/>
      <rect x="2"   y="50" width="22" height="60" rx="4"/>
      <path d="M-60,-70 Q-75,-48 -64,-28 M60,-70 Q75,-48 64,-28" stroke-width=".8"/>
      <circle cx="0" cy="-100" r="7" fill="#c9a227" opacity=".5"/>
    </g>

    <!-- ESTATUA AGUSTINIANA derecha (espejada) -->
    <g transform="translate(1290,470) scale(-1,1)" stroke="#c9a227" fill="none" stroke-width="1.3" opacity=".07">
      <ellipse cx="0" cy="-90" rx="38" ry="48"/>
      <path d="M-20,-58 Q0,-75 20,-58"/>
      <circle cx="-12" cy="-80" r="6"/>
      <circle cx="12" cy="-80" r="6"/>
      <rect x="-32" y="-40" width="64" height="85" rx="4"/>
      <path d="M-32,-40 L-55,32 M32,-40 L55,32"/>
      <rect x="-22" y="45" width="19" height="54" rx="3"/>
      <rect x="3"   y="45" width="19" height="54" rx="3"/>
      <circle cx="0" cy="-90" r="6" fill="#c9a227" opacity=".4"/>
    </g>

    <!-- MÁSCARA AGUSTINIANA fondo centro-derecha -->
    <g transform="translate(1080,380)" stroke="#c9a227" fill="none" stroke-width="1.2" opacity=".06">
      <ellipse cx="0" cy="0" rx="100" ry="125"/>
      <path d="M-45,-35 Q-22,-58 0,-35 Q22,-58 45,-35"/>
      <circle cx="-30" cy="-10" r="18"/>
      <circle cx="30" cy="-10" r="18"/>
      <path d="M-16,20 Q0,38 16,20"/>
      <path d="M0,-125 L0,-95 M-100,0 L-72,0 M100,0 L72,0 M0,125 L0,95"/>
      <path d="M-70,-88 L-50,-62 M70,-88 L50,-62"/>
    </g>

    <!-- CRUZ SOLAR San Agustín arriba derecha -->
    <g transform="translate(1330,160)" stroke="#c9a227" fill="none" stroke-width="1" opacity=".09">
      <circle cx="0" cy="0" r="32"/>
      <circle cx="0" cy="0" r="18"/>
      <path d="M0,-32 L0,32 M-32,0 L32,0 M-22,-22 L22,22 M22,-22 L-22,22"/>
      <circle cx="0" cy="0" r="5" fill="#c9a227" opacity=".5"/>
    </g>

    <!-- ROMBO decorativo arriba izquierda -->
    <g transform="translate(300,100)" stroke="#c9a227" fill="none" stroke-width="1" opacity=".08">
      <path d="M0,-28 L28,0 L0,28 L-28,0 Z"/>
      <path d="M0,-16 L16,0 L0,16 L-16,0 Z"/>
      <circle cx="0" cy="0" r="5" fill="#c9a227" opacity=".4"/>
    </g>

    <!-- GRECA lineal inferior -->
    <g stroke="#c9a227" stroke-width=".7" opacity=".06">
      <path d="M0 860 L1400 860"/>
      <?php for($x=0;$x<=1400;$x+=70): ?>
      <path d="M<?=$x?> 860 L<?=$x?> 835 L<?=($x+35)?> 835 L<?=($x+35)?> 860"/>
      <?php endfor; ?>
    </g>
  </svg>

  <span class="hero-tag">San Agustín · Huila · Colombia</span>
  <h1 class="hero-nombre"><?= $nombre ?><br/><span>Artesana & Tejedora</span></h1>
  <p class="hero-subtitulo">Macramé · Crochet · Mostacilla · Piedras Preciosas</p>

  <div class="hero-divider">
    <!-- Espiral central del héroe -->
    <svg width="40" height="40" viewBox="0 0 40 40" xmlns="http://www.w3.org/2000/svg">
      <path d="M20 20 m0,-16 a16,16 0 1,1-.05,0 m0,10 a10,10 0 1,1-.05,0 m0,6 a6,6 0 1,1-.05,0 m0,4 a4,4 0 1,1-.05,0"
            fill="none" stroke="#c9a227" stroke-width="1.3"/>
      <circle cx="20" cy="20" r="2.2" fill="#c9a227"/>
    </svg>
  </div>

  <div class="hero-cta">
    <a href="<?= $wa_link ?>" target="_blank" rel="noopener" class="btn-oro">
      💬 Escríbeme por WhatsApp
    </a>
    <a href="#servicios" class="btn-outline">Ver Creaciones</a>
  </div>
</section>

<!-- Borde ondulado Agustiniano entre secciones -->
<div class="sep-wave">
  <svg width="100%" height="34" viewBox="0 0 1200 34" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
    <path d="M0 17 Q60 4 120 17 Q180 30 240 17 Q300 4 360 17 Q420 30 480 17 Q540 4 600 17 Q660 30 720 17 Q780 4 840 17 Q900 30 960 17 Q1020 4 1080 17 Q1140 30 1200 17"
          fill="none" stroke="#c9a227" stroke-width="1" opacity=".3"/>
    <?php for($x=120;$x<=1080;$x+=120): ?>
    <circle cx="<?=$x?>" cy="17" r="2.8" fill="#c9a227" opacity=".28"/>
    <?php endfor; ?>
  </svg>
</div>

<!-- ═══ SOBRE MÍ ═══ -->
<section id="sobre">
  <div class="container">
    <div class="grid2">
      <div class="reveal">
        <span class="sec-label">Quién Soy</span>
        <h2 class="sec-titulo">Tejiendo el <span>Alma</span><br/>del Territorio</h2>
        <blockquote class="sobre-cita">
          "Entrelazo redes y puntadas en diferentes lugares de Colombia, combinando técnicas de viajeros, colegas del oficio y propias."
        </blockquote>
        <p class="sec-texto">
          Soy tejedora artesana en macramé, crochet y mostacilla.
          Mi inspiración nace del aliento de los seres que hacen posible este movimiento,
          y de la <em>riqueza natural que guarda cada territorio</em>.<br/><br/>
          El corazón de este proyecto son los <em>cristales, piedras preciosas y metales</em>,
          creando piezas cargadas de minimalismo, historia y belleza.
          Con fibras de hilo encerado, algodón, poliéster y seda.<br/><br/>
          La transformación de piedras preciosas en joyas elegantes y exclusivas
          <em>es la raíz de este proceso</em>.
        </p>
      </div>

      <!-- Símbolo San Agustín ilustración derecha -->
      <div class="reveal" style="display:flex;justify-content:center;align-items:center">
        <svg viewBox="0 0 320 340" style="width:100%;max-width:320px" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <radialGradient id="rg2" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stop-color="#c9a227" stop-opacity=".18"/>
              <stop offset="100%" stop-color="#c9a227" stop-opacity="0"/>
            </radialGradient>
          </defs>
          <circle cx="160" cy="170" r="135" fill="url(#rg2)"/>

          <!-- Espiral Agustiniana grande -->
          <path d="M160 170 m0,-108 a108,108 0 1,1-.1,0
                   m0,26 a82,82 0 1,1-.1,0
                   m0,26 a56,56 0 1,1-.1,0
                   m0,26 a30,30 0 1,1-.1,0
                   m0,20 a10,10 0 1,1-.1,0"
                fill="none" stroke="#c9a227" stroke-width="1.5" opacity=".7"/>
          <circle cx="160" cy="170" r="5" fill="#c9a227" opacity=".9"/>

          <!-- Máscara Agustiniana central -->
          <g transform="translate(160,158)" stroke="#c9a227" fill="none" stroke-width="1.3" opacity=".85">
            <ellipse cx="0" cy="0" rx="44" ry="55"/>
            <path d="M-20,-22 Q-10,-34 0,-22 Q10,-34 20,-22"/>
            <circle cx="-16" cy="-6" r="10"/>
            <circle cx="16" cy="-6" r="10"/>
            <circle cx="-16" cy="-6" r="4" fill="#c9a227" opacity=".4"/>
            <circle cx="16" cy="-6" r="4" fill="#c9a227" opacity=".4"/>
            <path d="M-10,18 Q0,30 10,18" stroke-width="1.4"/>
            <path d="M0,-55 L0,-40 M-44,0 L-30,0 M44,0 L30,0 M0,55 L0,40"/>
            <path d="M-31,-39 L-22,-27 M31,-39 L22,-27"/>
            <!-- Colmillos jaguar Agustiniano -->
            <path d="M-8,18 L-12,32 M8,18 L12,32" stroke-width="1.1"/>
          </g>

          <!-- Cruz solar arriba -->
          <g transform="translate(160,42)" stroke="#c9a227" fill="none" stroke-width="1" opacity=".6">
            <circle cx="0" cy="0" r="19"/>
            <path d="M0,-19 L0,19 M-19,0 L19,0 M-13,-13 L13,13 M13,-13 L-13,13"/>
            <circle cx="0" cy="0" r="5.5" fill="#c9a227" opacity=".4"/>
          </g>

          <!-- 4 esquinas con símbolo ancestral -->
          <g stroke="#c9a227" fill="none" stroke-width="1" opacity=".45">
            <path d="M22 22 L22 52 M22 22 L52 22"/>
            <path d="M298 22 L298 52 M298 22 L268 22"/>
            <path d="M22 318 L22 288 M22 318 L52 318"/>
            <path d="M298 318 L298 288 M298 318 L268 318"/>
            <circle cx="22" cy="22" r="3.5" fill="#c9a227" opacity=".6"/>
            <circle cx="298" cy="22" r="3.5" fill="#c9a227" opacity=".6"/>
            <circle cx="22" cy="318" r="3.5" fill="#c9a227" opacity=".6"/>
            <circle cx="298" cy="318" r="3.5" fill="#c9a227" opacity=".6"/>
          </g>

          <!-- Rombo abajo -->
          <g transform="translate(160,310)" stroke="#c9a227" fill="none" stroke-width="1" opacity=".5">
            <path d="M0,-16 L16,0 L0,16 L-16,0 Z"/>
            <path d="M0,-9 L9,0 L0,9 L-9,0 Z"/>
            <circle cx="0" cy="0" r="2.5" fill="#c9a227" opacity=".6"/>
          </g>

          <!-- Greca lateral izquierda -->
          <g stroke="#c9a227" fill="none" stroke-width=".8" opacity=".35">
            <?php for($y=80;$y<=260;$y+=30): ?>
            <path d="M5 <?=$y?> L18 <?=$y?> L18 <?=($y+15)?> L5 <?=($y+15)?>"/>
            <?php endfor; ?>
          </g>

          <!-- Greca lateral derecha -->
          <g stroke="#c9a227" fill="none" stroke-width=".8" opacity=".35">
            <?php for($y=80;$y<=260;$y+=30): ?>
            <path d="M315 <?=$y?> L302 <?=$y?> L302 <?=($y+15)?> L315 <?=($y+15)?>"/>
            <?php endfor; ?>
          </g>
        </svg>
      </div>
    </div>
  </div>
</section>

<!-- Separador Agustiniano cadena de espirales -->
<div style="overflow:hidden;padding:0 0 .5rem">
  <svg width="100%" height="42" viewBox="0 0 1200 42" preserveAspectRatio="xMidYMid meet" xmlns="http://www.w3.org/2000/svg">
    <?php for($x=60;$x<=1160;$x+=80): ?>
    <g transform="translate(<?=$x?>,21)">
      <path d="M0 0 m0,-16 a16,16 0 1,1-.05,0 m0,10 a10,10 0 1,1-.05,0 m0,6 a6,6 0 1,1-.05,0"
            fill="none" stroke="#c9a227" stroke-width="1" opacity=".35"/>
      <circle cx="0" cy="0" r="2" fill="#c9a227" opacity=".35"/>
    </g>
    <?php endfor; ?>
    <path d="M60 21 L1160 21" stroke="#c9a227" stroke-width=".4" stroke-dasharray="3 9" opacity=".18"/>
  </svg>
</div>

<!-- ═══ SERVICIOS ═══ -->
<section id="servicios">
  <!-- Borde superior Agustiniano -->
  <div style="position:absolute;top:0;left:0;width:100%;height:36px;overflow:hidden">
    <svg width="100%" height="36" viewBox="0 0 1200 36" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
      <path d="M0 18 Q50 4 100 18 Q150 32 200 18 Q250 4 300 18 Q350 32 400 18 Q450 4 500 18 Q550 32 600 18 Q650 4 700 18 Q750 32 800 18 Q850 4 900 18 Q950 32 1000 18 Q1050 4 1100 18 Q1150 32 1200 18"
            fill="none" stroke="#c9a227" stroke-width="1" opacity=".28"/>
      <?php for($x=100;$x<=1100;$x+=100): ?>
      <path d="M<?=$x?> 18 L<?=($x-6)?> 8 L<?=$x?> 18 L<?=($x+6)?> 8" fill="none" stroke="#c9a227" stroke-width=".8" opacity=".2"/>
      <?php endfor; ?>
    </svg>
  </div>

  <div class="container">
    <div style="text-align:center" class="reveal">
      <span class="sec-label">Lo que creo con mis manos</span>
      <h2 class="sec-titulo">Mis <span>Creaciones</span> & Servicios</h2>
    </div>

    <div class="grid-servicios">
      <?php foreach($servicios as $i => $s): ?>
      <div class="card-servicio reveal" style="transition-delay:<?= $i * 0.07 ?>s">
        <div class="card-icono"><?= $s['icono'] ?></div>
        <h3 class="card-titulo"><?= $s['titulo'] ?></h3>
        <p class="card-desc"><?= $s['desc'] ?></p>
      </div>
      <?php endforeach; ?>
    </div>
  </div>

  <!-- Borde inferior -->
  <div style="position:absolute;bottom:0;left:0;width:100%;height:36px;overflow:hidden">
    <svg width="100%" height="36" viewBox="0 0 1200 36" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
      <path d="M0 18 Q50 32 100 18 Q150 4 200 18 Q250 32 300 18 Q350 4 400 18 Q450 32 500 18 Q550 4 600 18 Q650 32 700 18 Q750 4 800 18 Q850 32 900 18 Q950 4 1000 18 Q1050 32 1100 18 Q1150 4 1200 18"
            fill="none" stroke="#c9a227" stroke-width="1" opacity=".28"/>
    </svg>
  </div>
</section>

<!-- ═══ FILOSOFÍA ═══ -->
<section id="filosofia">
  <div class="container manifiesto reveal">
    <span class="sec-label" style="display:block;text-align:center">Manifiesto</span>
    <h2 class="sec-titulo" style="text-align:center">El <span>Tejido</span> como<br/>Práctica de Vida</h2>

    <!-- Separador espiral central -->
    <div style="display:flex;align-items:center;gap:1.2rem;margin:2rem 0">
      <div style="flex:1;height:1px;background:linear-gradient(90deg,transparent,rgba(201,162,39,.4))"></div>
      <svg width="48" height="48" viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg">
        <path d="M24 24 m0,-20 a20,20 0 1,1-.05,0 m0,13 a13,13 0 1,1-.05,0 m0,8 a8,8 0 1,1-.05,0 m0,5 a5,5 0 1,1-.05,0"
              fill="none" stroke="#c9a227" stroke-width="1.3"/>
        <circle cx="24" cy="24" r="2.5" fill="#c9a227"/>
      </svg>
      <div style="flex:1;height:1px;background:linear-gradient(90deg,rgba(201,162,39,.4),transparent)"></div>
    </div>

    <p>El tejido es una <strong>práctica de paciencia</strong> que nace de manos creativas y tiempo. Produciendo con el alma en tiempos de inteligencia emocional.</p>

    <p>Cada creación lleva <strong>valor de lo hecho a mano</strong>, abrigando los caminos y uniendo hilos de historias.</p>

    <p class="frase-grande">"La mochila es una narrativa tejida,<br/>donde se teje el pensamiento y el movimiento.<br/>Su punto de partida es el espiral."</p>

    <p>Aquí también nos pensamos la importancia del <strong>autocuidado</strong> y trabajamos en una economía propia para potenciar productos como toallas ecológicas y cosméticos naturales.</p>

    <p>Las fibras de hilo encerado, algodón, poliéster y seda son el puente entre <strong>la tierra y quien la porta</strong>. Aquí todo es a mano.</p>

    <!-- Franja decorativa Agustiniana: cadena greca -->
    <div style="margin:3rem 0;overflow:hidden">
      <svg width="100%" height="50" viewBox="0 0 900 50" preserveAspectRatio="xMidYMid meet" xmlns="http://www.w3.org/2000/svg">
        <!-- Máscara pequeña central -->
        <g transform="translate(450,25)" stroke="#c9a227" fill="none" stroke-width="1" opacity=".45">
          <ellipse cx="0" cy="0" rx="18" ry="22"/>
          <path d="M-8,-8 Q0,-14 8,-8"/>
          <circle cx="-6" cy="-2" r="5"/>
          <circle cx="6" cy="-2" r="5"/>
          <path d="M-4,8 Q0,13 4,8"/>
        </g>
        <!-- Greca simétrica -->
        <?php
        $pts = [60,140,220,300,370];
        foreach($pts as $px):
        ?>
        <g transform="translate(<?=$px?>,25)" stroke="#c9a227" fill="none" stroke-width=".9" opacity=".35">
          <path d="M0,-14 L14,0 L0,14 L-14,0 Z"/>
          <circle cx="0" cy="0" r="3" fill="#c9a227" opacity=".4"/>
        </g>
        <g transform="translate(<?=(900-$px)?>,25)" stroke="#c9a227" fill="none" stroke-width=".9" opacity=".35">
          <path d="M0,-14 L14,0 L0,14 L-14,0 Z"/>
          <circle cx="0" cy="0" r="3" fill="#c9a227" opacity=".4"/>
        </g>
        <?php endforeach; ?>
        <path d="M0 25 L900 25" stroke="#c9a227" stroke-width=".3" stroke-dasharray="2 8" opacity=".18"/>
      </svg>
    </div>

    <p style="text-align:center;font-size:1.12rem;color:var(--oro-suave);font-style:italic">
      Cada piedra preciosa transformada en joya <strong>lleva la raíz de este proceso</strong>.
    </p>
  </div>
</section>

<!-- ═══ CONTACTO ═══ -->
<section id="contacto">
  <div class="container reveal">
    <span class="sec-label" style="display:block;text-align:center">Hablemos</span>
    <h2 class="sec-titulo" style="text-align:center">Conecta <span>Conmigo</span></h2>

    <div class="contacto-card">
      <!-- Máscara grande de fondo -->
      <svg style="position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);width:440px;height:440px;opacity:.04;pointer-events:none" viewBox="0 0 440 440" xmlns="http://www.w3.org/2000/svg">
        <g stroke="#c9a227" fill="none" stroke-width="1.5">
          <ellipse cx="220" cy="220" rx="165" ry="200"/>
          <path d="M145 175 Q175 140 195 175 Q210 140 220 175 Q230 140 245 175 Q265 140 295 175"/>
          <ellipse cx="175" cy="200" rx="35" ry="38"/>
          <ellipse cx="265" cy="200" rx="35" ry="38"/>
          <path d="M190 270 Q220 305 250 270"/>
          <path d="M200 270 L192 295 M240 270 L248 295"/>
          <path d="M220 20 L220 55 M220 385 L220 420 M55 220 L90 220 M385 220 L350 220"/>
          <!-- Espiral frente -->
          <path d="M220 220 m0,-55 a55,55 0 1,1-.1,0 m0,34 a34,34 0 1,1-.1,0 m0,22 a22,22 0 1,1-.1,0"/>
          <circle cx="220" cy="220" r="7" fill="#c9a227" opacity=".5"/>
        </g>
      </svg>

      <p style="font-size:1.1rem;line-height:1.85;margin-bottom:1.8rem;opacity:.9;position:relative;z-index:1">
        ¿Quieres una pieza personalizada, conocer mis talleres o conversar sobre el tejido?<br/>
        <em style="color:var(--oro-suave)">Escríbeme con amor 💛</em>
      </p>

      <div class="contacto-info" style="position:relative;z-index:1">
        <div class="contacto-fila">
          <span>📍</span><span>San Agustín, Huila · Colombia</span>
        </div>
        <div class="contacto-fila">
          <span>📞</span><span>301 596 7607</span>
        </div>
      </div>

      <div style="display:flex;flex-wrap:wrap;justify-content:center;gap:.8rem;margin-top:1rem;position:relative;z-index:1">
        <!-- WhatsApp -->
        <a href="<?= $wa_link ?>" target="_blank" rel="noopener" class="btn-wa">
          <svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
            <path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z"/>
          </svg>
          Escríbeme por WhatsApp
        </a>
        <!-- Instagram -->
        <a href="<?= $instagram ?>" target="_blank" rel="noopener" class="btn-ig">
          <svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
            <path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zm0-2.163c-3.259 0-3.667.014-4.947.072-4.358.2-6.78 2.618-6.98 6.98-.059 1.281-.073 1.689-.073 4.948 0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98 1.281.058 1.689.072 4.948.072 3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98-1.281-.059-1.69-.073-4.949-.073zm0 5.838c-3.403 0-6.162 2.759-6.162 6.162s2.759 6.163 6.162 6.163 6.162-2.759 6.162-6.163c0-3.403-2.759-6.162-6.162-6.162zm0 10.162c-2.209 0-4-1.79-4-4 0-2.209 1.791-4 4-4s4 1.791 4 4c0 2.21-1.791 4-4 4zm6.406-11.845c-.796 0-1.441.645-1.441 1.44s.645 1.44 1.441 1.44c.795 0 1.439-.645 1.439-1.44s-.644-1.44-1.439-1.44z"/>
          </svg>
          Instagram
        </a>
      </div>
    </div>
  </div>
</section>

<!-- ═══ FOOTER ═══ -->
<footer>
  <!-- Borde de rombos Agustinianos -->
  <div style="margin-bottom:1.8rem;overflow:hidden">
    <svg width="100%" height="26" viewBox="0 0 900 26" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
      <?php for($x=45;$x<=880;$x+=90): ?>
      <g transform="translate(<?=$x?>,13)">
        <path d="M0,-9 L9,0 L0,9 L-9,0 Z" fill="none" stroke="#c9a227" stroke-width=".8" opacity=".35"/>
        <circle cx="0" cy="0" r="1.8" fill="#c9a227" opacity=".3"/>
      </g>
      <?php endfor; ?>
      <path d="M0 13 L900 13" stroke="#c9a227" stroke-width=".3" stroke-dasharray="2 6" opacity=".15"/>
    </svg>
  </div>
  <p>
    Hecho con <span>✨</span> y amor artesanal por<br/>
    <span style="font-family:'Cinzel Decorative',serif;font-size:.9rem"><?= $nombre ?></span><br/>
    <span style="font-size:.7rem;opacity:.5">San Agustín, Huila · Colombia · <?= date('Y') ?></span><br/><br/>
    <span style="font-size:.68rem;opacity:.35;letter-spacing:.1em">TEJIENDO TERRITORIO · TEJIENDO IDENTIDAD</span>
  </p>
</footer>

<script>
// Cursor personalizado
const cursor = document.getElementById('cursor');
document.addEventListener('mousemove', e => {
  cursor.style.left = e.clientX + 'px';
  cursor.style.top  = e.clientY + 'px';
});
document.querySelectorAll('a, button, .card-servicio').forEach(el => {
  el.addEventListener('mouseenter', () => cursor.classList.add('big'));
  el.addEventListener('mouseleave', () => cursor.classList.remove('big'));
});

// Scroll reveal
const obs = new IntersectionObserver(entries => {
  entries.forEach(e => { if (e.isIntersecting) e.target.classList.add('visible'); });
}, { threshold: 0.1 });
document.querySelectorAll('.reveal').forEach(el => obs.observe(el));
</script>
</body>
</html>