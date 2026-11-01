const fs = require('fs');
const s = fs.readFileSync('mv/compositions/stage.html','utf8');
const a = s.indexOf('<script>') + 8;
const b = s.lastIndexOf('</script>');
new Function(s.slice(a, b));
console.log('stage.html script parses OK');
