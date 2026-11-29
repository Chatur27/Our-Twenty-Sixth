import test from 'node:test';import assert from 'node:assert/strict';import {ConceptBag,variants,money} from '../core/commerce.js';import ocean from '../projects/ocean-lab/project.js';import ember from '../projects/ember-lab/project.js';
test('both product configurations contain valid variants',()=>{assert.equal(variants(ocean.product).length,2);assert.equal(variants(ember.product).length,2)});
test('bag aggregates integer cents and removes line items',()=>{const b=new ConceptBag();b.add(ocean,'50ml');b.add(ocean,'50ml');b.add(ember,'100ml');assert.equal(b.count,3);assert.equal(b.total,43000);b.remove(ocean.id+':50ml');assert.equal(b.count,1);assert.equal(b.total,14000)});
test('reject invalid variant and malformed price',()=>{assert.throws(()=>new ConceptBag().add(ocean,'bad'));assert.throws(()=>variants({variants:[{id:'x',label:'x',cents:-1}]}))});
test('format price',()=>assert.equal(money(14500),'€145'));
