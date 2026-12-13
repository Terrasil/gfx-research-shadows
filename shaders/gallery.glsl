// Display-only material and environment pass. The measured visibility buffer
// and reference path receive exactly the same geometry as the comparison arms.
layout(binding=5) uniform sampler2D uFigureDepth;
uniform int uGallery;
uniform mat4 uFigureInverse;
float grain(vec2 q){
    vec3 p=fract(vec3(q.xyx)*vec3(.1031,.103,.0973));
    p+=dot(p,p.yzx+33.33);
    return fract((p.x+p.y)*p.z);
}
float galleryValueNoise2D(vec2 q){
    vec2 i=floor(q),f=fract(q); f=f*f*(3.-2.*f);
    return mix(mix(grain(i),grain(i+vec2(1,0)),f.x),mix(grain(i+vec2(0,1)),grain(i+1.),f.x),f.y);
}
float stoneNoise(vec2 p){
    return .57*galleryValueNoise2D(p)+.28*galleryValueNoise2D(2.4*p+3.)+.15*galleryValueNoise2D(5.1*p-4.);
}
vec3 skyBackdrop(vec3 d){
    bool gate=uGallery==1;
    float x=atan(d.x,-d.z),h=d.y;
    float clouds=stoneNoise(vec2(x*4.,h*17.));
    vec3 air=gate?vec3(.99,.74,.51):vec3(.84,.941,.99);
    vec3 sky=mix(air,gate?vec3(.31,.60,.77):vec3(.064,.417,.77),smoothstep(.0,.39,h));
    sky+=.2*smoothstep(.5,.8,clouds);
    float sun=length(d-normalize(vec3(.99,.17,-1)));
    if(gate)sky+=vec3(1.,.5,.18)*.62*exp(-4.*sun);
    for(int i=0;i<4;i++){
        float j=float(i);
        float X=x*(3.+j)+9.*j;
        float ridge=.103-.046*j+.135*(stoneNoise(vec2(X,j))-.5);
        if(i>1){
            float tree=fract(42.*x+stoneNoise(vec2(13.*x,j))*.65);
            ridge+=.032*(1.-abs(tree*2.-1.))*(.38+grain(vec2(floor(x*42.),j)))+.01*stoneNoise(vec2(x*260.,d.y*133.));
        }
        vec3 tint=gate?mix(vec3(.56,.45,.42),vec3(.043,.13,.12),j*.31):
                       mix(vec3(.40,.64,.76),vec3(.026,.22,.23),j*.31);
        float valley=smoothstep(-.30,-.015,h);
        tint=mix(tint*vec3(.69,.85,.67),tint, valley);
        tint*=.84+.25*stoneNoise(vec2(31.*x,12.*h)+j);
        sky=mix(sky,tint*(.94+.10*clouds),1.-smoothstep(ridge-.001,ridge+.001,h));
    }
    return sky;
}
vec3 finishGallery(vec2 uv,vec3 n,vec3 paint,float vis){
    float z=texture(uFigureDepth,uv).r;
    vec4 a=uFigureInverse*vec4(uv*2.-1.,-1.,1.);
    vec4 b=uFigureInverse*vec4(uv*2.-1.,2.*z-1.,1.);
    vec3 p=b.xyz/b.w,ray=p-a.xyz/a.w,d=normalize(ray);
    vec3 sky=skyBackdrop(d);
    if(z>=1. || dot(n,n)<.1) return sky;
    bool gate=uGallery==1;
    float h=stoneNoise(2.3*p.xz);
    if(texture(uNormal,uv).a>.5){
        vec2 uv0=p.xz*vec2(.72,1.14);
        uv0.x+=.5*mod(floor(uv0.y),2.);
        vec2 edge=.5-abs(fract(uv0)-.5);
        float seam=min(edge.x,edge.y);
        vec3 tile=gate?vec3(.635,.545,.43):vec3(.94,.728,.51);
        paint=tile*(.79+.16*grain(floor(uv0))+.14*h);
        paint*=.68+.32*smoothstep(.0,.017,seam);
        if(gate){
            float border=abs(p.x);
            if(border>2.42)paint=mix(vec3(.115,.155,.063),vec3(.50,.37,.11),h)*(.79+.32*galleryValueNoise2D(p.xz*27.));
            if(abs(border-2.42)<.097)paint=vec3(.24,.206,.177);
            if(abs(border-2.18)<.022)paint=vec3(.32,.23,.15);
        }else{
            float trim=min(abs(abs(p.x)-2.4),abs(abs(p.z)-1.64));
            if(trim<.09&&abs(p.x)<2.49&&abs(p.z)<1.73)paint=vec3(.04,.23,.24);
        }
    }else{
        vec2 wall=abs(n.y)>.5?p.xz:vec2(p.x+p.z,p.y);
        paint*=.90+.17*stoneNoise(wall*6.);
        if(paint.r>paint.g*1.7)
            paint*=.88+.20*galleryValueNoise2D((abs(p.y)>3.15?wall.yx:wall)*vec2(37.,2.));
        if(gate && abs(abs(p.x)-3.38)<.27 && p.y>1.06 && p.y<1.58 && abs(n.y)<.2){
            float t=abs(n.z)>.5?abs(abs(p.x)-3.38):abs(p.z-(p.x<0.?-1.98:1.55));
            if(t>.185||t<.018||abs(p.y-1.32)<.015)paint=vec3(.049,.028,.022);
            else paint=vec3(1.5,.69,.14);
        }
    }
    vec3 fill=vec3(.225,.285,.37)*(.80+.20*n.y);
    vec3 c=paint*(fill+vec3(1.07,.86,.61)*max(dot(n,uSun),0.)*vis);
    float farView=smoothstep(12.,18.,length(ray));
    return mix(c,sky,farView);
}
