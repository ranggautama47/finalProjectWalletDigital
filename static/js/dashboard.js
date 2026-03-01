document.addEventListener("DOMContentLoaded", function () {

    const weeklyData = window.weeklyData || { income: 0, expense: 0 };
    const monthlyData = window.monthlyData || { income: 0, expense: 0 };

    // Weekly Chart
    new Chart(document.getElementById("weeklyChart"), {
        type: "bar",
        data: {
            labels: ["Income", "Expense"],
            datasets: [{
                label: "Weekly",
                data: [weeklyData.income, weeklyData.expense],
                backgroundColor: ["#28c76f", "#ea5455"]
            }]
        },
        options: {
            responsive: true
        }
    });

    // Monthly Chart
    new Chart(document.getElementById("monthlyChart"), {
        type: "bar",
        data: {
            labels: ["Income", "Expense"],
            datasets: [{
                label: "Monthly",
                data: [monthlyData.income, monthlyData.expense],
                backgroundColor: ["#28c76f", "#ea5455"]
            }]
        },
        options: {
            responsive: true
        }
    });

});
