// Optional audio asset. No source means no request, no synthetic substitute.
export class AudioManager {
  constructor(src){this.audio=src?new Audio(src):null;this.enabled=false;this.generation=0;if(this.audio){this.audio.loop=true;this.audio.volume=.35;this.audio.preload='none';}}
  async toggle(){if(!this.audio)return false;const token=++this.generation;if(this.enabled){this.enabled=false;this.audio.pause();return false;}this.enabled=true;try{await this.audio.play();if(token!==this.generation||!this.enabled){if(!this.enabled)this.audio.pause();return this.enabled;}return true;}catch{if(token===this.generation)this.enabled=false;return this.enabled;}}
  reset(){if(this.audio){try{this.audio.currentTime=0;}catch{}}}
  dispose(){this.generation++;this.enabled=false;if(this.audio){this.audio.pause();this.audio.removeAttribute('src');this.audio.load();}}
}
