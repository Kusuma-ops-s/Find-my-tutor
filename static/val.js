// Set your desired valid year here
const validYear = 2025;

window.onload = function() {
  const currentYear = new Date().getFullYear();
  if (currentYear !== validYear) {
    // Redirect to error page if the year does not match
    window.location.href = "/error";
  }
};
