Module(function iOSGPUTest() {
  this.exports = {
    getRenderer: async function() { return "apple gpu"; },
    fallbackTest: function() { return "apple gpu"; },
    hash: function() { return ""; },
    hash3d: function() { return ""; },
    primeTest: function() { return ""; }
  };
});
