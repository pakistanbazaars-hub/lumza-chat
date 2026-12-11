// V97 Message Code Lock: isolated reference implementation, no production data.
// The server must authenticate admin/recipient identity before invoking these transitions.
export function normalizeCode(s) { return String(s ?? '').normalize('NFKC').trim().toLowerCase(); }
export class CodeLock {
  constructor(recipient, sender) {
    if (!recipient || !sender || recipient===sender) throw Error('Distinct participants required');
    this.recipient=recipient; this.sender=sender; this.offer=null; this.consent=false;
    this.open=false; this.messages=new Map();
  }
  assign(actor, code) {
    if (!actor?.isAdmin) throw Error('Administrator required');
    const n=normalizeCode(code); if(!n || n.length>64) throw Error('Invalid code');
    if(this.offer!==n){this.offer=n;this.consent=false;this.open=false;}
  }
  agree(actor) { this.checkRecipient(actor); if(!this.offer) throw Error('No offer'); this.consent=true;this.open=false; }
  revoke(actor) { this.checkRecipient(actor); this.consent=false;this.open=false; }
  disable(actor) { if(!actor?.isAdmin) throw Error('Administrator required');this.consent=false;this.offer=null;this.open=false; }
  checkRecipient(actor) {if(actor!==this.recipient) throw Error('Recipient required');}
  unlock(actor,code){this.checkRecipient(actor); if(!this.consent||normalizeCode(code)!==this.offer)return false;this.open=true;return true;}
  receive(message){
    if(message.sender!==this.sender || message.recipient!==this.recipient) return false; // no impact on other chats
    if(!message.id)throw Error('Message ID required');
    if(!this.messages.has(message.id))this.messages.set(message.id,{...message, delivered:false,read:false,hidden:false});return true;
  }
  inbox(actor){this.checkRecipient(actor);if(this.consent&&!this.open)return [];return [...this.messages.values()].filter(m=>!m.hidden).map(m=>({...m}));}
  delivered(actor, ids){this.checkRecipient(actor);if(this.consent&&!this.open)return; for(const id of ids){const m=this.messages.get(id);if(m&&!m.hidden)m.delivered=true;}}
  read(actor, visibleIds){this.checkRecipient(actor);if(this.consent&&!this.open)return;for(const id of visibleIds){const m=this.messages.get(id);if(m&&!m.hidden&&m.delivered)m.read=true;}}
  back(actor){this.checkRecipient(actor);if(this.consent&&this.open)for(const m of this.messages.values())if(m.read)m.hidden=true;this.open=false;}
  status(id){const m=this.messages.get(id);return !m?null:m.read?'read':m.delivered?'delivered':'pending';}
}
