/* Stacks the S&OP grid's rows when its columns no longer fit, so it never
   scrolls sideways (LAILARA_DESIGN_SYSTEM.md, Layout / At every width). */
(function () {
  var MIN_WIDTH = 820; // the columns' 800px plus a vertical scrollbar

  function fit(api, width) {
    if (!width) return; // hidden tab
    var stack = width < MIN_WIDTH;
    if (api.getColumn('stacked').isVisible() === stack) return;
    var others = api.getColumns().map(function (c) { return c.getColId(); })
      .filter(function (id) { return id !== 'stacked'; });
    api.setGridOption('headerHeight', stack ? 0 : undefined);
    api.setColumnsVisible(['stacked'], stack);
    api.setColumnsVisible(others, !stack);
    if (!stack) api.resetRowHeights();
  }

  function attach() {
    var el = document.getElementById('sop-grid');
    if (!el || !window.dash_ag_grid) return false;
    dash_ag_grid.getApiAsync('sop-grid').then(function (api) {
      new ResizeObserver(function () { fit(api, el.clientWidth); }).observe(el);
    });
    return true;
  }

  var timer = setInterval(function () { if (attach()) clearInterval(timer); }, 200);
})();
