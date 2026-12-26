s=open('app.tpl').read().replace('%%SHOP%%',open('shop.fragment').read())
open('kit/Paw160-J16.html','w').write(s)
g=s.split('<script>')[1].split('</script>')[0]
open('app.test.js','w').write("""let all={};const document={getElementById:i=>all[i]??=( {value:({mode:'down',step:0,mass:6.5,eff:.75,rise:180,run:300})[i]})};
"""+g+"""
for(const m of ['down','up','loaded']){el('mode').value=m;for(let n=0;n<=1000;n++){el('step').value=n;render();if(el('fig').innerHTML.includes('NaN'))throw Error(m)}console.log(m,el('values').innerHTML.match(/<b>(.*?)<.b>/g))}console.log(el('reserve').innerHTML.match(/<b>(.*?)<.b>/g))""")
