/* Renders the S&OP grid's Flag column as a tag (styles in flag-tags.css). */
var dagcomponentfuncs = (window.dashAgGridComponentFunctions =
  window.dashAgGridComponentFunctions || {});

dagcomponentfuncs.FlagTag = function (props) {
  return React.createElement(
    'span',
    { className: 'flag-tag', 'data-flag': props.value },
    props.value
  );
};

/* One S&OP row as a labelled block, for grids too narrow for columns.
   Labels and values come from the grid's own columns; empty values are skipped. */
dagcomponentfuncs.StackedRow = function (props) {
  var e = React.createElement;
  var lines = props.api.getColumns().map(function (col) {
    var def = col.getColDef();
    if (def.field === 'stacked' || def.field === 'product_name') return null;
    var value =
      def.field === 'deadline_flag'
        ? e(dagcomponentfuncs.FlagTag, { value: props.data.deadline_flag })
        : props.api.getCellValue({
            rowNode: props.node,
            colKey: col,
            useFormatter: true,
          });
    if (value === '' || value == null) return null;
    return e(
      'div',
      { key: def.field, className: 'stacked-row-line' },
      e('span', { className: 'stacked-row-label' }, def.headerName),
      e('span', null, value)
    );
  });
  return e(
    'div',
    { className: 'stacked-row' },
    e('div', { className: 'stacked-row-lead' }, props.data.product_name),
    lines
  );
};
