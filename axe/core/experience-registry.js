import {validateProject} from './timeline.js';
import {Engine} from './engine.js';
// A family supplies validation, renderer and view lifecycle; core does not assume product geometry.
export class ExperienceRegistry {
 constructor(){this.families=new Map();this.projects=new Map()}
 registerFamily(key,{validate=()=>{},createRenderer}={}){
  if(typeof key!=='string'||!/^[a-z][a-z0-9-]{0,39}$/.test(key)||this.families.has(key)||typeof validate!=='function'||typeof createRenderer!=='function')throw Error('Invalid or duplicate experience family');
  this.families.set(key,{validate,createRenderer});return this;
 }
 register(family,project){
  const adapter=this.families.get(family);if(!adapter)throw Error('Unknown experience family');
  const copy=structuredClone(project);validateProject(copy);adapter.validate(copy);
  if(this.projects.has(copy.id))throw Error('Duplicate project identity');
  this.projects.set(copy.id,{family,project:copy});return this;
 }
 get(id){const item=this.projects.get(id);if(!item)throw Error('Unknown experience project');return {family:item.family,project:structuredClone(item.project)}}
 create(id,context,options){
  const {family,project}=this.get(id);const renderer=this.families.get(family).createRenderer(context,structuredClone(project));
  if(!renderer||typeof renderer.render!=='function')throw Error('Invalid experience renderer');
  try{return new Engine(project,renderer,options)}catch(e){renderer.dispose?.();throw e}
 }
 list(){return [...this.projects].map(([id,{family,project}])=>({id,family,brand:project.brand}))}
}
