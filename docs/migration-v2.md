# Migrating to v2

## Rendering backend

Starting with zipreport 2.0.0, support for the electron-based zipreport-cli rendering backend is removed. Using
[zipreport-server](https://github.com/zipreport/zipreport-server) version 2.0.0 or later, preferably via Docker, is now
the recommended approach. See [installation](install.md) for details.

## JavaScript events

The behavior of the JS event approach has also changed: PDF rendering is now triggered via console message, instead of
dispatching an event. **If you use JS events to trigger rendering, you need to update your templates.**

Old method:

```javascript
// signal PDF generation after all DOM changes are performed
document.dispatchEvent(new Event('zpt-view-ready'))
```

New method, starting with v2.0.0:

```javascript
// signal PDF generation after all DOM changes are performed
console.log('zpt-view-ready')
```

See [building templates](build_templates.md#waiting-for-javascript-execution-before-rendering) for a complete example.
