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
