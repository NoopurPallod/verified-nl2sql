export const API_BASE = "http://localhost:8000";

export const DATABASES = [
  { label: "Sample: Company (demo)", value: "data/company.sqlite" },
  { label: "Concert & Singers", value: "spider_data/database/concert_singer/concert_singer.sqlite" },
  { label: "World (countries)", value: "spider_data/database/world_1/world_1.sqlite" },
  { label: "Cars & Makers", value: "spider_data/database/car_1/car_1.sqlite" },
  { label: "Dog Kennels", value: "spider_data/database/dog_kennels/dog_kennels.sqlite" },
  { label: "Museum Visits", value: "spider_data/database/museum_visit/museum_visit.sqlite" },
  { label: "Employee Hire & Evaluation", value: "spider_data/database/employee_hire_evaluation/employee_hire_evaluation.sqlite" },
  { label: "Social Network", value: "spider_data/database/network_1/network_1.sqlite" },
  { label: "WTA Tennis Rankings", value: "spider_data/database/wta_1/wta_1.sqlite" },
];

// Real, verified-working sample questions per database -- also used to drive
// the dynamic input placeholder, so the placeholder always matches whichever
// database is currently selected.
export const SAMPLE_QUESTIONS = {
  "data/company.sqlite": [
    "What is the average salary in Engineering?",
    "How many employees are in each department?",
    "Who has the highest salary?",
  ],
  "spider_data/database/concert_singer/concert_singer.sqlite": [
    "What is the total number of singers?",
    "Show name, country, and age for all singers ordered oldest to youngest",
    "List singer names and number of concerts for each singer",
    "What is the average and maximum capacity of all stadiums?",
  ],
  "spider_data/database/world_1/world_1.sqlite": [
    "What is the average population of countries in Asia?",
    "Which continent speaks the most languages?",
    "Return the names and surface areas of the 5 largest countries",
    "Count the number of countries in Asia",
  ],
  "spider_data/database/car_1/car_1.sqlite": [
    "What is the number of cars with more than 4 cylinders?",
    "Which country has the most car makers?",
    "What are the makers and models?",
    "How many continents are there?",
  ],
  "spider_data/database/dog_kennels/dog_kennels.sqlite": [
    "How much does the most expensive charge type cost?",
    "Count the number of dogs that went through a treatment",
    "Find the number of professionals who have not treated any dogs",
    "What are each owner's first and last name and their dog's size?",
  ],
  "spider_data/database/museum_visit/museum_visit.sqlite": [
    "What is the name of the museum that had no visitor yet?",
    "How many visitors below age 30 are there?",
    "What are the average and maximum tickets bought in all visits?",
    "Find the museum with the most staff members",
  ],
  "spider_data/database/employee_hire_evaluation/employee_hire_evaluation.sqlite": [
    "Which employee received the biggest bonus?",
    "How many different store locations are there?",
    "Count the number of employees",
    "Which shop has the most employees?",
  ],
  "spider_data/database/network_1/network_1.sqlite": [
    "Show all the grades of the high schoolers",
    "Count the number of high schoolers in grades 9 or 10",
    "Which grade has the most high schoolers?",
    "Return the names of friends of the high school student Kyle",
  ],
  "spider_data/database/wta_1/wta_1.sqlite": [
    "How many distinct countries do players come from?",
    "What are the names of tournaments with more than 10 matches?",
    "Find the first name and country code of the oldest player",
    "List first name and birth date of players from country code USA",
  ],
};

const SQL_KEYWORDS = /\b(SELECT|FROM|WHERE|JOIN|LEFT|INNER|ON|GROUP BY|ORDER BY|HAVING|LIMIT|AS|AND|OR|NOT|IN|COUNT|AVG|SUM|MIN|MAX|DISTINCT|DESC|ASC|UNION|INTERSECT|EXCEPT|NULL)\b/gi;

export function highlightSql(sql) {
  if (!sql) return "";
  const escaped = sql.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  return escaped.replace(SQL_KEYWORDS, '<span class="text-brand font-medium">$1</span>');
}
