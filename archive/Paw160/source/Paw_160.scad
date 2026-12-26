// 1:1 unloaded linkage gauge. Units mm. 0=full A1 plate, 1..6=one part.
// 1 thigh, 2 shin, 3 wheel, 4 fixed pivot, 5 flanged bushing (make 3), 6 keeper washer (make 3).
part=0;
$fn=96;
L=160; T=4; pivot=8.3; shaft=7.8; M3=3.5; R=45;
module circ(x,y,r){translate([x,y]) circle(r=r);}
module pill(x1,y1,x2,y2,r){hull(){circ(x1,y1,r);circ(x2,y2,r);}}
module hub(r,count,rSlot){
 difference(){
  circle(r=r,$fn=144);
  circle(d=pivot);
  for(i=[0:count-1])rotate(360*i/count+180/count)
    pill(15,0,r-rSlot-5,0,rSlot);
 }
}
module strut(shortEnd=false){
 b=shortEnd?18:38;
 difference(){
  union(){
   hub(38,8,4.2);
   translate([L,0])hub(b,shortEnd?4:8,shortEnd?1.8:4.2);
   difference(){
     pill(12,0,L-12,0,18);
     circ(0,0,33);circ(L,0,b-5);
     for(m=[0,1]) translate([55+36*m,0])pill(-4,0,4,0,9);
     if(shortEnd)translate([125,0])pill(-5,0,5,0,10);
   }
  }
  circle(d=pivot);circ(L,0,pivot/2);
  // One or two holes in the straight rail identify the link.
  for(i=[0:shortEnd?1:0])circ(73,-3.6+7.2*i,1.8);
 }
}
module wheel(){
 difference(){
  circle(r=R,$fn=192); circle(d=pivot);
  for(i=[0:7])rotate(i*45){
   hull(){circ(15,0,3.8);circ(31,0,8.5);}
   circ(41.8,0,1.05);
  }
 }
}
module datum(){
 difference(){
  circle(r=38,$fn=144); circle(d=pivot);
  for(i=[0:3])rotate(90*i){
   rotate(45)hull(){circ(13,0,4);circ(24,0,9);}
   translate([20,-1])square([15,2]);
   circ(12,0,1.8);
  }
 }
}
module bush(){
 difference(){
  union(){
   cylinder(d=14,h=1.8);
   cylinder(d=shaft,h=1.8+2*T+.4);
  }
  translate([0,0,-.2]) cylinder(d=M3,h=2*T+3);
 }
}
module make(n){
 if(n==1)linear_extrude(T)strut();
 if(n==2)linear_extrude(T)strut(true);
 if(n==3)linear_extrude(T)wheel();
 if(n==4)linear_extrude(T)datum();
 if(n==5)bush();
 if(n==6)linear_extrude(1.6) difference(){circle(d=14);circle(d=M3);}
}
if (part==0){
 translate([48,48])make(1);
 translate([48,129])make(2);
 translate([199,200])make(3);
 translate([48,209])make(4);
 for(i=[0:2]) translate([104+i*18,210])make(5);
 for(i=[0:2]) translate([104+i*18,189])make(6);
}else make(part);
