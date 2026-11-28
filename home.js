(function () {
  var nav = document.querySelector('nav');
  if (nav) {
    var onScroll = function () {
      nav.classList.toggle('scrolled', window.scrollY > 8);
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  var playBtn = document.querySelector('a.bg-gray-900');
  if (playBtn) playBtn.classList.add('play-btn-animated');

  function animateValue(obj, start, end, duration) {
      var startTimestamp = null;
      var step = function(timestamp) {
          if (!startTimestamp) startTimestamp = timestamp;
          var progress = Math.min((timestamp - startTimestamp) / duration, 1);
          var easeProgress = progress === 1 ? 1 : 1 - Math.pow(2, -10 * progress);
          var currentVal = Math.floor(easeProgress * (end - start) + start);
          obj.innerHTML = currentVal + (obj.dataset.suffix || '');
          if (progress < 1) {
              window.requestAnimationFrame(step);
          }
      };
      window.requestAnimationFrame(step);
  }

  if (!('IntersectionObserver' in window)) return;
  // С этого места и ниже — только украшение. Метку ставим здесь, а не
  // раньше: до неё страница обязана быть видимой сама по себе.
  document.documentElement.classList.add('js-anim');

  var statNums = document.querySelectorAll('.stat-num');
  statNums.forEach(function(el) {
      var text = el.innerText.trim();
      var num = parseInt(text.replace(/\D/g, '')); 
      if (!isNaN(num)) {
          el.dataset.target = num;
          el.dataset.suffix = text.replace(/[0-9]/g, ''); 
          el.innerText = '0' + el.dataset.suffix;
      }
  });

  var staggerContainers = ['#content-features', '#content-reasons', '#content-tech'];
  staggerContainers.forEach(function(selector) {
      var container = document.querySelector(selector);
      if (container) {
          var children = container.querySelectorAll(selector === '#content-features' ? 'div' : 'li');
          children.forEach(function(child) { child.classList.add('stagger-item'); });
      }
  });
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) {
          var target = e.target;

          if (target.classList.contains('reveal')) {
              target.classList.add('shown');
          }

          if (target.classList.contains('stamp')) {
              target.classList.add('shown');
          }

          if (target.classList.contains('stat-band')) {
              var nums = target.querySelectorAll('.stat-num');
              nums.forEach(function(numEl) {
                  if (numEl.dataset.target) {
                      animateValue(numEl, 0, parseInt(numEl.dataset.target), 2000);
                      delete numEl.dataset.target; 
                  }
              });
          }

          if (staggerContainers.includes('#' + target.id)) {
              var items = target.querySelectorAll('.stagger-item');
              items.forEach(function(item, index) {
                  setTimeout(function() {
                      item.classList.add('shown');
                  }, index * 120);
              });
          }

          io.unobserve(target);
      }
    });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.04 });

  // Первый экран (header) не наблюдаем вовсе — он обязан быть виден сразу.
  document.querySelectorAll('section, .stamp, #content-features, #content-reasons, #content-tech').forEach(function (el) {
      if (!el.classList.contains('stagger-item') && !el.classList.contains('stamp') && !staggerContainers.includes('#' + el.id)) {
          el.classList.add('reveal');
      }
      io.observe(el);
  });
})();
