(function(){
  var nav=document.querySelector('.nav'),menu=document.querySelector('.menu'),b=document.querySelector('.burger');
  addEventListener('scroll',function(){nav.classList.toggle('scrolled',scrollY>8)},{passive:true});
  if(b)b.addEventListener('click',function(){var o=menu.classList.toggle('open');b.setAttribute('aria-expanded',o)});
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.12});
  document.querySelectorAll('.rv').forEach(function(el){io.observe(el)});
  document.querySelectorAll('.pyr,.canva-pyr').forEach(function(svg){
    var tip=svg.closest('.pyr-wrap');tip=tip&&tip.querySelector('.pyr-tip');if(!tip)return;var def=tip.innerHTML;
    svg.querySelectorAll('.t,.hot').forEach(function(t){
      function show(){tip.innerHTML='<b>'+t.dataset.name+'</b><span>'+t.dataset.lens+' · '+t.dataset.desc+'</span>'}
      t.addEventListener('mouseenter',show);t.addEventListener('focus',show);
      t.addEventListener('mouseleave',function(){tip.innerHTML=def});t.addEventListener('blur',function(){tip.innerHTML=def});
      t.addEventListener('click',function(){if(t.dataset.href)location.href=t.dataset.href});
      t.addEventListener('keydown',function(e){if(e.key==='Enter'&&t.dataset.href)location.href=t.dataset.href});
    });
  });
  var sel=document.querySelector('#contact-form select[name=topic]');
  if(sel){var q=new URLSearchParams(location.search),tp=q.get('topic')||q.get('onderwerp');if(tp&&[].some.call(sel.options,function(o){return o.value===tp}))sel.value=tp;}
  var f=document.querySelector('#contact-form');
  if(f)f.addEventListener('submit',function(e){e.preventDefault();var lines=[];
    f.querySelectorAll('input,select,textarea').forEach(function(el){var l=el.closest('label');var name=l?l.childNodes[0].textContent.trim():el.name;
      var v=el.tagName==='SELECT'?el.options[el.selectedIndex].text:el.value;if(v)lines.push(el.tagName==='TEXTAREA'?'\n'+v:name+': '+v)});
    var co=(f.querySelector('[name=company]')||{}).value||'';
    location.href='mailto:'+f.dataset.to+'?subject='+encodeURIComponent((f.dataset.subject||'Inquiry')+(co?' — '+co:''))+'&body='+encodeURIComponent(lines.join('\n'))});
})();
