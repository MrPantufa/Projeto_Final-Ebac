(function(){
  try{
    var KEY_Y='twiclone-scroll-y';
    var KEY_TO='twiclone-scroll-to';
    // restore
    window.addEventListener('DOMContentLoaded', function(){
      var toId = sessionStorage.getItem(KEY_TO);
      if (toId){
        var el = document.getElementById(toId);
        if(el){ el.scrollIntoView({block:'center'}); }
        sessionStorage.removeItem(KEY_TO);
        return;
      }
      var y = sessionStorage.getItem(KEY_Y);
      if(y !== null){
        window.scrollTo(0, parseInt(y,10) || 0);
        sessionStorage.removeItem(KEY_Y);
      }
    });
    // store on click of keep-scroll buttons
    document.addEventListener('click', function(e){
      var t = e.target.closest('.keep-scroll');
      if(!t) return;
      var to = t.getAttribute('data-keep-scroll-to');
      if(to && to !== 'top'){ sessionStorage.setItem(KEY_TO, to); }
      else { sessionStorage.setItem(KEY_Y, String(window.scrollY)); }
    }, true);
    // fallback: before unload
    window.addEventListener('beforeunload', function(){
      sessionStorage.setItem(KEY_Y, String(window.scrollY));
    });
  }catch(e){}
})();