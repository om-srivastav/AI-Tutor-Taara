/* =========================================================
   AI TUTOR — shared front-end helpers
   No backend yet: we use localStorage as a stand-in "session"
   so Rachita/Prince can swap it for real API calls later.
   ========================================================= */

const AITutor = (() => {

  const KEY = "aitutor_session";

  function getSession(){
    try{
      return JSON.parse(localStorage.getItem(KEY)) || defaultSession();
    }catch(e){
      return defaultSession();
    }
  }

  function defaultSession(){
    return {
      name: "",
      role: "student",       // student | teacher
      className: null,       // 1-5
      subject: null,         // Mathematics | Science | English | Hindi
      streak: 4,
      xp: 320,
      quizHistory: []        // {subject, className, score, total, date}
    };
  }

  function saveSession(patch){
    const current = getSession();
    const next = { ...current, ...patch };
    localStorage.setItem(KEY, JSON.stringify(next));
    return next;
  }

  function logQuizResult(entry){
    const s = getSession();
    s.quizHistory.push({ ...entry, date: new Date().toISOString() });
    s.xp += entry.score * 10;
    localStorage.setItem(KEY, JSON.stringify(s));
    return s;
  }

  /* ---------- confetti ---------- */
  const CONFETTI_COLORS = ["#FF6B6B","#4FB477","#3E9BDC","#9B6BD6","#FFC93D"];

  function confettiBurst(originEl, count = 26){
    const rect = originEl?.getBoundingClientRect?.();
    const originX = rect ? rect.left + rect.width/2 : window.innerWidth/2;
    for(let i=0;i<count;i++){
      const piece = document.createElement("div");
      piece.className = "confetti-piece";
      const size = 6 + Math.random()*8;
      piece.style.width = size+"px";
      piece.style.height = (size*0.5)+"px";
      piece.style.left = (originX + (Math.random()*160-80)) + "px";
      piece.style.background = CONFETTI_COLORS[i % CONFETTI_COLORS.length];
      const duration = 1.6 + Math.random()*1.2;
      piece.style.animationDuration = duration+"s";
      document.body.appendChild(piece);
      setTimeout(()=>piece.remove(), duration*1000 + 100);
    }
  }

  /* ---------- nav active state ---------- */
  function markActiveNav(){
    const file = location.pathname.split("/").pop() || "index.html";
    document.querySelectorAll(".nav-links a").forEach(a=>{
      if(a.getAttribute("href") === file) a.classList.add("active");
    });
  }

  /* ---------- entrance animation on cards ---------- */
  function popInOnScroll(){
    const items = document.querySelectorAll(".pop-in-scroll");
    if(!items.length) return;
    const io = new IntersectionObserver((entries)=>{
      entries.forEach(e=>{
        if(e.isIntersecting){
          e.target.classList.add("pop-in");
          io.unobserve(e.target);
        }
      });
    }, { threshold: .2 });
    items.forEach(el=>io.observe(el));
  }

  document.addEventListener("DOMContentLoaded", ()=>{
    markActiveNav();
    popInOnScroll();
  });

  return { getSession, saveSession, logQuizResult, confettiBurst };
})();
