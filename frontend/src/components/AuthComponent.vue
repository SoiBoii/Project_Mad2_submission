<template>
	<div class="auth-container">
		<div class="row justify-content-center">
			<div class="col-md-8 col-lg-6">
				<div class="card shadow">
					<div class="card-header bg-primary text-white">
						<h4 class="mb-0"><i class="bi bi-person-circle"></i> Authentication</h4>
					</div>
					<div class="card-body">
						<ul class="nav nav-tabs mb-3" id="authTabs" role="tablist">
							<li class="nav-item" role="presentation">
								<button class="nav-link" :class="{ active: activeTab === 'login' }" @click="activeTab = 'login'">Login</button>
							</li>
							<li class="nav-item" role="presentation">
								<button class="nav-link" :class="{ active: activeTab === 'register' }" @click="activeTab = 'register'">Register</button>
							</li>
						</ul>

						<div v-show="activeTab === 'login'">
							<form @submit.prevent="$emit('login', loginData)">
								<div class="mb-3">
									<label for="loginUsername" class="form-label">Username</label>
									<input type="text" class="form-control" id="loginUsername" v-model="loginData.username" required>
								</div>
								<div class="mb-3">
									<label for="loginPassword" class="form-label">Password</label>
									<input type="password" class="form-control" id="loginPassword" v-model="loginData.password" required>
								</div>
								<button type="submit" class="btn btn-primary w-100" :disabled="loading">
									<span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
									Login
								</button>
							</form>
						</div>

						<div v-show="activeTab === 'register'">
							<form @submit.prevent="$emit('register', registerData)">
								<div class="mb-3">
									<label for="regUsername" class="form-label">Username</label>
									<input type="text" class="form-control" id="regUsername" v-model="registerData.username" required>
								</div>
								<div class="mb-3">
									<label for="regEmail" class="form-label">Email</label>
									<input type="email" class="form-control" id="regEmail" v-model="registerData.email" required>
								</div>
								<div class="mb-3">
									<label for="regPassword" class="form-label">Password</label>
									<input type="password" class="form-control" id="regPassword" v-model="registerData.password" required minlength="6">
								</div>
								<button type="submit" class="btn btn-success w-100" :disabled="loading">
									<span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
									Register
								</button>
							</form>
						</div>
					</div>
				</div>
			</div>
		</div>
	</div>
</template>

<script>
export default {
	name: 'AuthComponent',
	props: {
		loading: {
			type: Boolean,
			default: false
		}
	},
	data() {
		return {
			activeTab: 'login',
			loginData: {
				username: '',
				password: ''
			},
			registerData: {
				username: '',
				email: '',
				password: ''
			}
		}
	}
}
</script>

<style scoped>
.auth-container {
	margin-top: 2rem;
}
.nav-link.active {
	background-color: #0d6efd !important;
	color: white !important;
}
</style>


