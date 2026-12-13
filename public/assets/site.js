(function(){
  var nav=document.querySelector('.nav'),menu=document.querySelector('.menu'),b=document.querySelector('.burger');
  addEventListener('scroll',function(){nav.classList.toggle('scrolled',scrollY>8)},{passive:true});
  if(b)b.addEventListener('click',function(){var o=menu.classList.toggle('open');b.setAttribute('aria-expanded',o)});
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.12});
  document.querySelectorAll('.rv').forEach(function(el){io.observe(el)});
  document.querySelectorAll('.pyr').forEach(function(svg){
    var tip=svg.parentNode.querySelector('.pyr-tip');if(!tip)return;var def=tip.innerHTML;
    svg.querySelectorAll('.t').forEach(function(t){
      function show(){tip.innerHTML='<b>'+t.dataset.name+'</b><span>'+t.dataset.lens+' · '+t.dataset.desc+'</span>'}
      t.addEventListener('mouseenter',show);t.addEventListener('focus',show);
      t.addEventListener('mouseleave',function(){tip.innerHTML=def});t.addEventListener('blur',function(){tip.innerHTML=def});
      t.addEventListener('click',function(){if(t.dataset.href)location.href=t.dataset.href});
      t.addEventListener('keydown',function(e){if(e.key==='Enter'&&t.dataset.href)location.href=t.dataset.href});
    });
  });
  var sel=document.querySelector('#contact-form select[name=topic]');
  if(sel){var tp=new URLSearchParams(location.search).get('topic');if(tp&&[].some.call(sel.options,function(o){return o.value===tp}))sel.value=tp;}
  var f=document.querySelector('#contact-form');
  if(f)f.addEventListener('submit',function(e){e.preventDefault();var d=new FormData(f);
    var body='Name: '+d.get('name')+'\nCompany: '+d.get('company')+'\nRole: '+d.get('role')+'\nTopic: '+d.get('topic')+'\n\n'+d.get('message');
    location.href='mailto:'+f.dataset.to+'?subject='+encodeURIComponent('NineBlocks inquiry — '+d.get('company'))+'&body='+encodeURIComponent(body)});
})();
