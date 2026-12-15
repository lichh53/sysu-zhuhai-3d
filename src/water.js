// Use the same world-space ripples regardless of triangle boundaries.
import {Color, DoubleSide, ShaderMaterial} from 'three'
export function water(){
  return new ShaderMaterial({
    side:DoubleSide,
    uniforms:{sky:{value:new Color(0xb9e3eb)}},
    vertexShader:`
      varying vec3 pos;
      void main(){
        pos = (modelMatrix * vec4(position, 1.)).xyz;
        gl_Position = projectionMatrix * viewMatrix * vec4(pos,1.);
      }`,
    fragmentShader:`
      varying vec3 pos;
      uniform vec3 sky;
      float wave(vec2 p){
        return sin(4.1*p.x + sin(7.3*p.y) + .58*sin(p.y*17.))
             * cos(2.28*p.x+12.7*p.y+sin(5.*p.x));
      }
      void main(){
        vec3 view=normalize(cameraPosition-pos);
        vec2 p=pos.xz;
        float dist=length(cameraPosition-pos);
        float v=wave(p)*.033+wave(p*.24)*.022;
        float shine=pow(1.-clamp(view.y+v,0.,1.),3.);
        vec3 base=mix(vec3(.024,.177,.216),vec3(.072,.35,.343),
                      .47+.18*sin(.23*p.y)+.23*cos(.18*p.x)+v*3.);
        vec3 surface=mix(base,sky,.05+.62*shine);
        surface+=.28*smoothstep(.033,.053,v)*exp(-dist/78.);
        gl_FragColor=vec4(mix(surface,sky,smoothstep(440.,1400.,dist)*.65),1.);
        #include <colorspace_fragment>
      }`
  })
}
