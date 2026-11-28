const tabs=document.querySelectorAll('.tab');
const secs=document.querySelectorAll('.lang');
tabs.forEach(t=>t.addEventListener('click',()=>{
  tabs.forEach(x=>x.classList.remove('active'));
  secs.forEach(x=>x.classList.remove('active'));
  t.classList.add('active');
  document.getElementById(t.dataset.l).classList.add('active');
  document.documentElement.lang=t.dataset.l;
  // Шапка и подвал ведут на главную того языка, что выбран: из встроенного браузера магазина выйти больше нечем.
  const home={en:'index.html',ru:'ru.html',he:'he.html'}[t.dataset.l];
  document.getElementById('brand').href=home;
  document.getElementById('home-foot').href=home;
}));
// Приложение открывает политику с якорем языка (#ru, #he): без этого водитель видел английский раздел.
const wanted=[...tabs].find(t=>'#'+t.dataset.l===location.hash);
if(wanted) wanted.click();
