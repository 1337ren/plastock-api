let token = "";

// LOGIN REAL
async function login(){
    const res = await fetch(API + "/login", {
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body: JSON.stringify({
            username: user.value,
            password: pass.value
        })
    });

    const data = await res.json();

    if(data.token){
        token = data.token;
        document.getElementById("login").classList.add("hidden");
        mostrar("dashboard");
        cargar();
    } else {
        alert("Error login");
    }
}