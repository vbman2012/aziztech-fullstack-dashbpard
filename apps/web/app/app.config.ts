export default defineAppConfig({
  ui: {
    colors: {
      primary: 'green',
      neutral: 'slate'
    },
    formField: {
      slots: {
        root: 'flex flex-col w-full',
        wrapper: 'w-full'
      }
    },
    input: {
      slots: {
        root: 'w-full'
      }
    },
    textarea: {
      slots: {
        root: 'w-full'
      }
    },
    select: {
      slots: {
        root: 'w-full'
      }
    }
  }
})
