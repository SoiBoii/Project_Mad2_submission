<template>
	<div class="parking-lot-component">
		<div class="card">
			<div class="card-header">
				<h5><i class="bi bi-building"></i> {{ lot.prime_location_name }}</h5>
			</div>
			<div class="card-body">
				<div class="row">
					<div class="col-md-6">
						<p><strong>Address:</strong> {{ lot.address || 'N/A' }}</p>
						<p><strong>Pin Code:</strong> {{ lot.pin_code || 'N/A' }}</p>
						<p><strong>Price per Hour:</strong> ₹{{ lot.price_per_hour }}</p>
					</div>
					<div class="col-md-6">
						<p><strong>Total Spots:</strong> {{ lot.number_of_spots }}</p>
						<p><strong>Available Spots:</strong> {{ lot.available_spots }}</p>
						<p><strong>Occupied Spots:</strong> {{ lot.number_of_spots - lot.available_spots }}</p>
					</div>
				</div>
				<div v-if="showActions" class="mt-3">
					<button v-if="userRole === 'admin'" class="btn btn-primary me-2" @click="$emit('edit', lot)">
						<i class="bi bi-pencil"></i> Edit
					</button>
					<button v-if="userRole === 'admin'" class="btn btn-danger me-2" @click="$emit('delete', lot.id)">
						<i class="bi bi-trash"></i> Delete
					</button>
					<button v-if="userRole === 'user' && lot.available_spots > 0" class="btn btn-success" @click="$emit('book', lot.id)">
						<i class="bi bi-check-circle"></i> Book Spot
					</button>
					<button v-if="userRole === 'user' && lot.available_spots === 0" class="btn btn-secondary" disabled>
						No Spots Available
					</button>
				</div>
			</div>
		</div>
	</div>
</template>

<script>
export default {
	name: 'ParkingLotComponent',
	props: {
		lot: {
			type: Object,
			required: true
		},
		userRole: {
			type: String,
			default: 'user'
		},
		showActions: {
			type: Boolean,
			default: true
		}
	}
}
</script>

<style scoped>
.parking-lot-component {
	margin-bottom: 1rem;
}
.card {
	box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}
</style>


