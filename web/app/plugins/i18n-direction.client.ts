export default defineNuxtPlugin((nuxtApp) => {
  const rtlLocales = ["ar", "he", "fa", "ur"];

  const updateDirection = (localeCode: string) => {
    const dir = rtlLocales.includes(localeCode) ? "rtl" : "ltr";
    document.documentElement.dir = dir;
    document.documentElement.lang = localeCode;
    document.body.style.direction = dir;
  };

  // Wait for i18n to be ready
  nuxtApp.hook("app:mounted", () => {
    const i18n = nuxtApp.$i18n as any;
    if (i18n) {
      // Set initial direction
      updateDirection(i18n.locale.value);

      // Watch for locale changes
      watch(
        () => i18n.locale.value,
        (newLocale: string) => {
          updateDirection(newLocale);
        },
      );
    }
  });
});
