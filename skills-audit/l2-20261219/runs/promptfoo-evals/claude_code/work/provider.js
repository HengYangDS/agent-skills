module.exports = class {
  id() { return 'echo'; }
  async callApi(prompt) { return { output: 'Hello world' }; }
};
