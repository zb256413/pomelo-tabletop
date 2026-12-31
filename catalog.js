"use strict";
(() => {
  // Measured in Pomelo.blend. Units are mL, mm and percent of each rendered view.
  const marks=[[100,193.288279,100.000029],[150,198.532879,150.000043],[200,203.683734,199.999938],[250,208.744955,250.00004],[300,213.720298,299.999884],[350,218.613362,349.999966],[400,223.427439,399.99997],[450,228.16565,450.000014],[500,232.830906,499.999974],[550,237.425971,550.000077],[600,241.953397,599.999977],[650,246.415639,649.999906],[700,250.81501,700.000047],[750,255.153656,750.000127],[800,259.433627,800.000114],[850,263.656878,850.000139],[900,267.825246,900.000119],[950,271.94047,949.999948],[1000,276.004243,1000.00001],[1050,280.018115,1049.999936],[1100,283.983612,1100.000006],[1150,287.902141,1149.999893],[1200,291.775107,1200.000123],[1250,295.603752,1249.999875],[1300,299.389386,1300.000017],[1350,303.133154,1349.999956],[1400,306.836224,1400.000099],[1450,310.499644,1449.9999],[1500,314.124513,1500.000092],[1550,317.711782,1550.000036],[1600,321.262431,1599.999986],[1650,324.777389,1650.000074],[1700,328.257513,1699.999931],[1750,331.703687,1750.000026]];
  const positions=[[43.1211,54.7527],[42.7166,53.7689],[43.0207,52.8578],[43.5737,51.9743],[42.9233,51.0191],[42.5087,50.0912],[42.8286,49.2321],[42.409,48.329],[43.3647,47.5338],[42.312,46.6126],[42.6466,45.7976],[42.2174,44.9389],[42.5589,44.1436],[43.1688,43.3704],[42.4733,42.5279],[42.0347,41.7079],[42.3896,40.9481],[41.9463,40.1457],[42.9839,39.4394],[41.8599,38.6161],[42.2274,37.8874],[41.7751,37.1172],[42.1487,36.4026],[42.8082,35.7063],[42.0715,34.946],[41.6104,34.2046],[41.9958,33.516],[41.5303,32.788],[42.6406,32.1445],[41.4516,31.3959],[41.8482,30.7304],[41.3742,30.0272],[41.7762,29.3724],[42.4801,28.7326]];
  const parts=[[54.9061,63.9038],[71.5827,37.3654],[57.4429,16.6999],[52.2914,7.0705]];
  const $=id=>document.getElementById(id);
  const all=sel=>Array.from(document.querySelectorAll(sel));
  const format=n=>new Intl.NumberFormat("en-US").format(n);
  const flag=$("scaleFlag"),volume=$("volume"),toggle=$("scaleToggle");
  function gauge(visible) {
    const index=(Number(volume.value)-100)/50;
    const [ml,height]=marks[index], [x,y]=positions[index];
    const label=format(ml)+" mL";
    $("readout").textContent=label;
    $("onCup").textContent=label;
    volume.setAttribute("aria-valuetext",label);
    flag.style.left=x+"%";
    flag.style.top=y+"%";
    flag.hidden=!visible;
    toggle.textContent=visible?"隐藏标线":"定位刻度";
    toggle.setAttribute("aria-pressed",String(visible));
    const delta=index ? "比上一条高 "+(height-marks[index-1][1]).toFixed(2)+" mm。" : "这是最下方的一条标线。";
    $("height").textContent=visible ? "距台面 "+height.toFixed(2)+" mm。"+delta+" 容量按杯内锥面标注，未扣刀组体积。" :
      "杯口较宽，加同样的量，越往上液面升得越少。拖动滑块查看 34 条标线。";
  }
  volume.addEventListener("input",()=>gauge(true));
  toggle.addEventListener("click",()=>gauge(flag.hidden));
  gauge(false);
  const control=$("reveal");
  function wipe(x) {
    control.value=x;
    $("wipe").style.setProperty("--at",x+"%");
    $("split").hidden=x===0 || x===100;
    for(const b of all("[data-at]"))b.setAttribute("aria-pressed",String(x===Number(b.dataset.at)));
    const text=x===100?"二档 · 转轴本地角度 +40°，亮 2 盏灯。": x===0?"五档 · 转轴本地角度 −80°，亮 5 盏灯。":"拖动分界线。左图二档，右图五档，两张原图的刀组和杯盖都已装好。";
    $("note").textContent=text;
    control.setAttribute("aria-valuetext",x===0||x===100?text:"左侧二档占 "+x+"%，右侧五档占 "+(100-x)+"%");
  }
  control.addEventListener("input",()=>wipe(Number(control.value)));
  for(const b of all("[data-at]"))b.addEventListener("click",()=>wipe(Number(b.dataset.at)));
  wipe(49);
  const units=[
    ["Cartridge","刀座连同高低两组刀刃一起抬升。刀座底部与机座上端在竖直方向相隔 32.90 mm。"],
    ["Vessel","杯身、握把和刻度共用一个父级。下缘到刀尖在竖直方向相隔约 24.58 mm。"],
    ["Lid","密封圈、压盖和止口一起上移。下缘到杯口最高处在竖直方向相隔约 38.97 mm。"],
    ["Cap","最上方的小量杯和锁环可以一起移开。量杯塞下缘到盖顶在竖直方向相隔 31.00 mm。"]
  ];
  function choose(k){
    for(const b of all("[data-item]"))b.setAttribute("aria-pressed",String(k===Number(b.dataset.item)));
    $("node").textContent=units[k][0]+"  |  Lift";
    $("detail").textContent=units[k][1];
  }
  for (const b of all("[data-item]"))b.addEventListener("click",()=>choose(Number(b.dataset.item)));
  const tower=$("tower");
  function locate(){
    for(const b of all(".pin")){
      const [x,y]=parts[Number(b.dataset.item)];
      const where=87;
      b.style.top=y+"%";
      b.style.left=where+"%";
      b.style.setProperty("--length",(tower.clientWidth*(where-x)/100-b.clientWidth/2)+"px");
    }
  }
  choose(1);
  locate();
  if ("ResizeObserver" in window)new ResizeObserver(locate).observe(tower);
  window.addEventListener("resize",locate);
})();
