# Replace Auto Clean eligibility with the authenticated Message Code state.
replace(" const enabled=!!ctx&&state==='enabled';"," const enabled=!!ctx&&state==='enabled';")
replace(" const prior=sendMessage;"," window.v107CodeEnabled=(o,c)=>!!(checked&&state==='enabled'&&ctx?.owner===o&&ctx?.cid===c&&current()?.key===ctx.key);\n const prior=sendMessage;")
old=Path('v106/read-report.html').read_text()
replace(old,Path('v107/read-report.html').read_text())
