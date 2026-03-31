

let menuBtn = document.getElementById("menuBtn");
let sidebar = document.getElementById("sidebar");
let main = document.getElementById("main-content");

menuBtn.onclick = function(){

    sidebar.classList.toggle("active");
    sidebar.classList.toggle("show");
    main.classList.toggle("active");

}

function openPopup(){
document.getElementById("billPopup").style.display="block";
}

function closePopup(){
document.getElementById("billPopup").style.display="none";
}

function printBill(){
window.print();
}
