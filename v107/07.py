# Tapping the enlarged participant again restores the equal grid.
replace("s.selected=id;s.v107Layout='single';paint(s);","if(s.v107Layout==='single'&&s.selected===id){s.v107Layout='grid';}else{s.selected=id;s.v107Layout='single';}paint(s);")
