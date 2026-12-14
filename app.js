/* ==========================
   JAPHETH WRAPPED 2026
   PREMIUM STORY ENGINE
========================== */

const slides =
document.querySelectorAll(".slide");

const progressBars =
document.querySelectorAll(".progress-fill");

const nextBtn =
document.getElementById("next");

const prevBtn =
document.getElementById("prev");

const restartBtn =
document.getElementById("restart");

let currentSlide = 0;

let autoplayInterval;

const slideDuration = 8000;

/* ==========================
   COUNTER ANIMATION
========================== */

function animateCounters(slide){

const counters =
slide.querySelectorAll(".counter");

counters.forEach(counter=>{

let target =
parseInt(counter.dataset.target);

let current = 0;

counter.innerText = "0";

const increment =
Math.max(1, target/80);

function updateCounter(){

current += increment;

if(current < target){

counter.innerText =
Math.floor(current)
.toLocaleString();

requestAnimationFrame(updateCounter);

}else{

counter.innerText =
target.toLocaleString();

}

}

updateCounter();

});

}

/* ==========================
   PROGRESS BARS
========================== */

function resetProgressBars(){

progressBars.forEach(bar=>{

bar.style.transition = "none";

bar.style.width = "0%";

});

}

function startProgressBar(index){

const bar = progressBars[index];

if(!bar) return;

setTimeout(()=>{

bar.style.transition =

`width ${slideDuration}ms linear`;

bar.style.width = "100%";

},50);

}

/* ==========================
   SHOW SLIDE
========================== */

function showSlide(index){

slides.forEach(slide=>{

slide.classList.remove("active");

});

slides[index]
.classList.add("active");

resetProgressBars();

for(let i=0;i<index;i++){

progressBars[i].style.width = "100%";

}

startProgressBar(index);

animateCounters(slides[index]);

currentSlide = index;

restartAutoplay();

}

/* ==========================
   NEXT SLIDE
========================== */

function nextSlide(){

let next =
currentSlide + 1;

if(next >= slides.length){

next = slides.length - 1;

}

showSlide(next);

}

/* ==========================
   PREVIOUS
========================== */

function previousSlide(){

let prev =
currentSlide - 1;

if(prev < 0){

prev = 0;

}

showSlide(prev);

}

/* ==========================
   AUTOPLAY
========================== */

function restartAutoplay(){

clearInterval(
autoplayInterval
);

autoplayInterval =
setInterval(()=>{

if(currentSlide <
slides.length - 1){

nextSlide();

}else{

clearInterval(
autoplayInterval
);

}

}, slideDuration);

}

/* ==========================
   NAVIGATION BUTTONS
========================== */

nextBtn.addEventListener(
"click",
nextSlide
);

prevBtn.addEventListener(
"click",
previousSlide
);

/* ==========================
   REPLAY
========================== */

if(restartBtn){

restartBtn.addEventListener(
"click",
()=>{

showSlide(0);

window.scrollTo(0,0);

}
);

}

/* ==========================
   KEYBOARD SUPPORT
========================== */

document.addEventListener(
"keydown",
e=>{

if(e.key==="ArrowRight"){

nextSlide();

}

if(e.key==="ArrowLeft"){

previousSlide();

}

}
);

/* ==========================
   MOBILE SWIPE
========================== */

let startX = 0;

document.addEventListener(
"touchstart",
e=>{

startX =
e.touches[0].clientX;

}
);

document.addEventListener(
"touchend",
e=>{

const endX =
e.changedTouches[0].clientX;

const difference =
startX - endX;

if(difference > 50){

nextSlide();

}

if(difference < -50){

previousSlide();

}

}
);

/* ==========================
   TAB VISIBILITY
========================== */

document.addEventListener(
"visibilitychange",
()=>{

if(document.hidden){

clearInterval(
autoplayInterval
);

}else{

restartAutoplay();

}

}
);

/* ==========================
   PARTICLE SYSTEM
========================== */

const canvas =
document.getElementById(
"particles"
);

const ctx =
canvas.getContext("2d");

function resizeCanvas(){

canvas.width =
window.innerWidth;

canvas.height =
window.innerHeight;

}

resizeCanvas();

window.addEventListener(
"resize",
resizeCanvas
);

const particles = [];

const particleCount = 150;

for(let i=0;
    i<particleCount;
    i++){

particles.push({

x:
Math.random()
* canvas.width,

y:
Math.random()
* canvas.height,

size:
Math.random()*2+1,

speed:
Math.random()*0.8+0.2,

opacity:
Math.random()

});

}

function drawParticles(){

ctx.clearRect(
0,
0,
canvas.width,
canvas.height
);

particles.forEach(p=>{

ctx.beginPath();

ctx.fillStyle =

`rgba(
255,
255,
255,
${p.opacity}
)`;

ctx.arc(

p.x,
p.y,
p.size,

0,

Math.PI*2

);

ctx.fill();

p.y -= p.speed;

if(p.y < 0){

p.y =
canvas.height;

p.x =
Math.random()
* canvas.width;

}

});

requestAnimationFrame(
drawParticles
);

}

drawParticles();

/* ==========================
   OPTIONAL
   FLOATING EFFECT
========================== */

setInterval(()=>{

const active =

document.querySelector(
".slide.active .content"
);

if(active){

active.animate([

{

transform:
"translateY(0px)"

},

{

transform:
"translateY(-6px)"

},

{

transform:
"translateY(0px)"

}

],{

duration:4000,

iterations:1

});

}

},4000);

/* ==========================
   INITIALIZATION
========================== */

showSlide(0);

console.log(
"Japheth Wrapped 2026 Loaded"
);
window.addEventListener(
"load",
()=>{

setTimeout(()=>{

const loader =

document.getElementById(
"loader"
);

if(loader){

loader.style.opacity="0";

setTimeout(()=>{

loader.remove();

},1000);

}

},2000);

});