const response = { success: true, data: { categories: [], default_category: "default" } };
console.log(response.data || response);
